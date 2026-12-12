"""Guarded OFFLINE region review. Supplied proposals only; no model or apply API."""
import copy
import hashlib
import json
import stat
from pathlib import Path
import tempfile
import threading
import uuid

from coding_workflow import validate_request
from evaluations.checkpoints import atomic_write, timestamp
from git_checkpoints import SafetyError, _reparse
from multi_file_tasks import MultiFileTask
from proposal_protocol import MAX_RESPONSE_BYTES, proposal_schema
from resource_readiness import check_readiness, workload_guard
from review_audit import _observe
from selected_regions import prepare_regions
from alfha.review_python import python_notes

_KEY = object()
MAX_REPORT_BYTES = 2_000_000


def _ready():
    evidence = check_readiness('regression')
    if evidence.get('ready') is not True:
        raise SafetyError('Offline review resource readiness unavailable: ' + json.dumps(evidence, ensure_ascii=True))
    return evidence


def open_region_review(request, selections):
    """Inspect explicitly authorized files and prepare one offline response handle."""
    request = copy.deepcopy(validate_request(request))
    proposal_schema(request, allow_line_arrays=True)
    with workload_guard('regression'):
        readiness = _ready()
        source, snapshot, contents = _observe(request['source_repository'], request['authorized_files'])
        if len(json.dumps({'request': request, 'contents': contents}, ensure_ascii=True).encode()) > MAX_RESPONSE_BYTES:
            raise SafetyError('Offline context exceeds 65536-byte limit; scope the task explicitly')
        resolver = prepare_regions(request, contents, snapshot, selections)
        base = Path(tempfile.gettempdir()).absolute()
        if any(_reparse(p) for p in (base, *base.parents)) or base.resolve().is_relative_to(source):
            raise SafetyError('Evidence storage must be outside source and contain no links')
        root = Path(tempfile.mkdtemp(prefix='alfha-region-review-', dir=base))
        return OfflineRegionReview(_KEY, root, resolver, source, contents, readiness)


class OfflineRegionReview:
    def __init__(self, key, root, resolver, source, contents, readiness):
        if key is not _KEY:
            raise SafetyError('Open a fresh offline review; no report loading or resume')
        self._resolver, self._source = resolver, source
        self._contents = copy.deepcopy(contents)
        self._root = root
        self._identity = (root.stat().st_dev, root.stat().st_ino)
        self._nonce = uuid.uuid4().hex
        (root/'ownership.txt').write_text(self._nonce, encoding='ascii')
        self._saved_digest = None
        self._used = False
        self._lock = threading.Lock()
        manifest = resolver.view()
        self._report = {'schema_version': 1, 'run_id': uuid.uuid4().hex,
            'protocol': 'selected-regions-v3-offline', 'status': 'awaiting_offline_proposal',
            'started_utc': timestamp(), 'report_path': str(self.report_path),
            'request': manifest['request'], 'starting_commit': manifest['source_snapshot']['head'],
            'starting_source_snapshot': manifest['source_snapshot'], 'region_manifest': manifest,
            'inspected_files': copy.deepcopy(contents), 'resource_preparation': readiness,
            'model_requests': 0, 'source_application': False, 'candidate_execution': 'disabled',
            'functional_correctness': 'not_tested', 'ready_for_human_review': False,
            'consumed': False, 'errors': [], 'combined_diff': '', 'validation': None,
            'budget': 6, 'budget_used': 0, 'applied_temporary_paths': [],
            'workspace_discarded': True, 'source_unchanged': True,
            'missing_required_changes': [], 'rejected_changes': []}
        self._save()

    @property
    def report_path(self):
        return self._root/'report.json'

    def report(self):
        return copy.deepcopy(self._report)

    def preview(self):
        if self._used:
            raise SafetyError('Offline review already consumed')
        manifest = self._resolver.view()
        return {'scope': 'Offline temporary staging only; no generation, execution or source application',
            'manifest_sha256': self._resolver.report()['manifest_sha256'],
            'task': manifest['request']['description'], 'source_repository': str(self._source),
            'starting_commit': manifest['source_snapshot']['head'],
            'authorized_files': manifest['request']['authorized_files'],
            'file_hashes': manifest['file_hashes'], 'regions': manifest['regions'],
            'operation_budget': 6, 'report_path': str(self.report_path)}

    def prompt(self, input_fn=input, emit=print):
        """Owner previews regions, then selects one bounded fixture JSON file."""
        preview = self.preview()
        emit('OFFLINE ONLY: supplied proposal data; no model request or source application.')
        emit(json.dumps(preview, ensure_ascii=True, indent=2))
        try:
            answer = input_fn('Type stage-offline MANIFEST_DIGEST, or cancel: ')
            if answer == 'cancel':
                return self.cancel()
            if answer != 'stage-offline ' + preview['manifest_sha256']:
                raise SafetyError('Require exact stage-offline and displayed manifest digest')
            self._report['owner_confirmation'] = {'manifest_sha256': preview['manifest_sha256'],
                'scope': 'Offline staging only; no execution or source application',
                'identity': 'Explicit caller input; human identity not authenticated'}
            path = Path(input_fn('Exact path to supplied UTF-8 proposal JSON file: ')).absolute()
            if any(_reparse(p) for p in (path, *path.parents)) or not stat.S_ISREG(path.stat().st_mode):
                raise SafetyError('Proposal must be a regular file without linked ancestors')
            with path.open('rb') as stream:
                data = stream.read(MAX_RESPONSE_BYTES + 1)
            if len(data) > MAX_RESPONSE_BYTES:
                raise SafetyError('Proposal exceeds 65536-byte limit; nothing was staged')
            self._report['supplied_proposal_path'] = str(path)
            return self.stage(data.decode('utf-8'))
        except (EOFError, KeyboardInterrupt):
            if self._used:
                raise
            return self.cancel()
        except (SafetyError, OSError, ValueError, UnicodeError) as exc:
            if self._used:
                raise  # Preserve a staging/persistence failure; never overwrite it.
            self.cancel()
            self._report.update(status='rejected', ready_for_human_review=False)
            self._report['errors'].append(type(exc).__name__ + ': ' + str(exc)[:1000])
            self._save()
            return self.report()

    def _save(self):
        for p in (self._root, *self._root.parents):
            if _reparse(p):
                raise SafetyError('Evidence storage link detected')
        if (self._root.stat().st_dev, self._root.stat().st_ino) != self._identity:
            raise SafetyError('Evidence storage identity changed')
        marker = self._root/'ownership.txt'
        if _reparse(marker) or marker.stat().st_nlink != 1 or marker.read_text(encoding='ascii') != self._nonce:
            raise SafetyError('Evidence ownership changed')
        if self._saved_digest is not None:
            if _reparse(self.report_path) or self.report_path.stat().st_nlink != 1:
                raise SafetyError('Evidence report link detected')
            with self.report_path.open('rb') as stream:
                raw = stream.read(MAX_REPORT_BYTES + 1)
            if hashlib.sha256(raw).hexdigest() != self._saved_digest:
                raise SafetyError('Evidence report changed; do not overwrite')
        self._report['checkpoint_utc'] = timestamp()
        if len(json.dumps(self._report, ensure_ascii=False, allow_nan=False).encode()) > MAX_REPORT_BYTES:
            raise SafetyError('Report size limit exceeded; evidence is not truncated')
        atomic_write(self.report_path, self._report)
        self._saved_digest = hashlib.sha256(self.report_path.read_bytes()).hexdigest()

    def cancel(self):
        with self._lock:
            if self._used:
                raise SafetyError('Offline review already consumed')
            self._used = True
            self._resolver.cancel()
            self._report.update(status='cancelled', consumed=True, source_unchanged=None)
            self._save()
            return self.report()


    def _capture(self, task):
        inspection = task.inspect()
        self._report['combined_diff'] = inspection['diff']
        self._report['per_file'] = inspection['per_file']
        self._report['final_files'] = {name: task.read_text(name) for name in self._contents}
        self._report['candidate_hashes'] = {name: hashlib.sha256(text.encode()).hexdigest()
            for name, text in self._report['final_files'].items()}
        if inspection['stale']:
            raise SafetyError('Source changed while capturing temporary changes')

    def stage(self, response):
        """Consume one supplied offline document; stage only in owned temporary Git."""
        with self._lock:
            if self._used:
                raise SafetyError('Offline review consumed; no replay or retry')
            self._used = True
            self._report.update(consumed=True, status='checking_offline_proposal', source_unchanged=None)
            task = None
            try:
                with workload_guard('regression'):
                    try:
                        self._report['resource_staging'] = _ready()
                        self._report['budget_used'] = 1
                        if not isinstance(response, str) or len(response.encode('utf-8')) > MAX_RESPONSE_BYTES:
                            raise SafetyError('Require supplied UTF-8 proposal text of at most 65536 bytes')
                        self._report['raw_response'] = response
                        self._save()
                        task = MultiFileTask.prepare(self._source, list(self._contents))
                        self._report.update(workspace_discarded=False, status='resolving_offline_proposal')
                        with task:
                            current = {name: task.read_text(name) for name in self._contents}
                            resolved = self._resolver.resolve(response, current_contents=current,
                                                               current_snapshot=task.starting_snapshot)
                            self._report['resolution'] = self._resolver.report()
                            self._report['budget_used'] = self._resolver.report()['budget_used']
                            self._report['missing_required_changes'] = self._resolver.report()['missing_required_changes']
                            if task.inspect()['stale']:
                                raise SafetyError('Source changed before temporary staging')
                            self._report['status'] = 'staging_offline_proposal'
                            self._save()
                            for name, text in resolved.items():
                                task.write_text(name, text)
                                self._report['applied_temporary_paths'].append(name)
                                self._capture(task)
                                self._save()
                            self._report['validation'] = task.validate()
                            self._capture(task)
                            if task.inspect()['stale']:
                                raise SafetyError('Source changed during offline review')
                    finally:
                        if task is not None:
                            self._report['workspace_discarded'] = task.state == 'discarded'
                            # Existing guarded inspection, not an unguarded embedded path read.
                            _, latest, current = _observe(self._source, self._report['request']['authorized_files'])
                            self._report['source_unchanged'] = (latest == self._report['starting_source_snapshot']
                                                               and current == self._contents)
                if not self._report['workspace_discarded'] or self._report['source_unchanged'] is not True:
                    raise SafetyError('Source or cleanup verification failed')
                passed = self._report['validation'] and self._report['validation']['passed']
                ready = bool(passed and not self._report['missing_required_changes'])
                self._report.update(status='offline_review_ready' if ready else
                    ('offline_review_incomplete' if passed else 'static_validation_failed'),
                    ready_for_human_review=ready)
            except BaseException as exc:
                self._report.update(status='interrupted' if isinstance(exc, KeyboardInterrupt) else 'rejected',
                                    ready_for_human_review=False)
                self._report['errors'].append(type(exc).__name__ + ': ' + str(exc)[:1000])
                self._report['resolution'] = self._resolver.report()
                self._report['budget_used'] = max(self._report['budget_used'], self._resolver.report()['budget_used'])
            finally:
                if not self._resolver.report()['consumed']:
                    self._resolver.cancel()
                self._report['resolution'] = self._resolver.report()
                self._report['python_review_notes'] = python_notes(self._report)
                self._report['completed_utc'] = timestamp()
                self._save()
            return self.report()


def main(argv=None, *, input_fn=input, emit=print):
    """Interactive offline selection; never generates a proposal."""
    import argparse
    from review_report import render_diff
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    handle = None
    try:
        emit('OFFLINE region review: select files/ranges; supply your own proposal JSON. No model calls.')
        source = input_fn('Absolute Git repository root: ').strip()
        description = input_fn('Task description: ').strip()
        files, selections = {}, []
        emit('Read/modify files, one path and inclusive line range at a time. Blank path ends selection.')
        while True:
            name = input_fn('Read/modify file: ').strip()
            if not name:
                break
            if name in files:
                raise SafetyError('Duplicate file selection')
            fields = input_fn('Start and end lines (example: 61 61): ').split()
            if len(fields) != 2 or any(not field.isascii() or not field.isdecimal() for field in fields):
                raise SafetyError('Require two decimal integer line numbers')
            files[name] = ['read', 'modify']
            selections.append({'filename': name, 'start_line': int(fields[0]), 'end_line': int(fields[1])})
            if len(selections) > 6:
                raise SafetyError('At most six selected regions')
        emit('Additional read-only files; blank ends selection.')
        while True:
            name = input_fn('Read-only file: ').strip()
            if not name:
                break
            if name in files:
                raise SafetyError('Duplicate file selection')
            files[name] = ['read']
            if len(files) > 50:
                raise SafetyError('At most 50 authorized files')
        handle = open_region_review({'description': description, 'source_repository': source,
            'authorized_files': files, 'validation_requirements': {'static': True, 'docker_execution': False}}, selections)
        emit('Retained report: ' + str(handle.report_path))
        result = handle.prompt(input_fn=input_fn, emit=emit)
        emit('Status: ' + result['status'])
        emit(render_diff(result))
        emit('Retained report: ' + str(handle.report_path))
        return 0 if result['status'] == 'cancelled' or result['ready_for_human_review'] else 2
    except (SafetyError, OSError, ValueError, EOFError, KeyboardInterrupt) as exc:
        emit('Offline review stopped: ' + ascii(str(exc)))
        if handle is not None:
            emit('Retained report: ' + str(handle.report_path))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
