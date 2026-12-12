"""One-use review audit prototype. No apply, execution, model, or resume API."""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import uuid

from coding_workflow import validate_request
from evaluations.checkpoints import timestamp
from git_checkpoints import SafetyError, _reparse
from multi_file_tasks import MultiFileTask
from alfha.review_acceptance import assessment
from proposal_protocol import proposal_schema

_CONSTRUCTION_KEY = object()
MAX_ARTIFACT_BYTES = 2_000_000


def _bytes(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode()


def _hash(value):
    return hashlib.sha256(value).hexdigest()


def _observe(source, authorization):
    # Existing root/link/file guards run before source reads. Staging is discarded.
    task = MultiFileTask.prepare(source, list(authorization))
    with task:
        result = (task.source, copy.deepcopy(task.starting_snapshot),
                  {name: task.read_text(name) for name in authorization})
    if task.state != 'discarded':
        raise SafetyError('Audit inspection cleanup unavailable')
    return result


def open_review(report, *, source_repository, authorized_files):
    """Owner supplies source/scope independently; embedded paths grant no access."""
    if not isinstance(report, dict):
        raise SafetyError('Require a review report object, not a saved decision')
    report = copy.deepcopy(report)
    request = validate_request(report.get('request'))
    proposal_schema(request, allow_line_arrays=True)
    owner = validate_request({**request, 'source_repository': str(source_repository),
                              'authorized_files': authorized_files})
    if owner != request:
        raise SafetyError('Owner source and authorization must match the review exactly')
    authorized_files = owner['authorized_files']
    if (type(report.get('schema_version')) is not int or report.get('schema_version') != 1 or report.get('source_application') is not False or
            report.get('candidate_execution') != 'disabled'):
        raise SafetyError('Require an interactive review-only artifact')
    payload = _bytes(report)
    if len(payload) > MAX_ARTIFACT_BYTES:
        raise SafetyError('Audit artifact exceeds 2 MB; nothing is truncated')
    source, snapshot, initial = _observe(source_repository, owner['authorized_files'])
    if snapshot != report.get('starting_source_snapshot') or snapshot['head'] != report.get('starting_commit'):
        raise SafetyError('Source is stale or starting snapshot evidence is unavailable')
    if initial != report.get('inspected_files'):
        raise SafetyError('Inspected source bytes differ from the current source')
    files, hashes = report.get('final_files'), report.get('candidate_hashes')
    if not isinstance(files, dict) or not isinstance(hashes, dict) or set(files) != set(authorized_files):
        raise SafetyError('Require all retained authorized candidate snapshots')
    for name, text in files.items():
        if not isinstance(text, str) or hashes.get(name) != _hash(text.encode()):
            raise SafetyError('Candidate snapshot hash mismatch: ' + name)
        if 'modify' not in authorized_files[name] and text != initial[name]:
            raise SafetyError('Read-only context was changed')
    manifest = {'schema_version':1, 'audit_only':True, 'created_utc':timestamp(),
                'audit_id':uuid.uuid4().hex,
                'source_repository':str(source), 'source_snapshot':snapshot,
                'owner_authorization':copy.deepcopy(authorized_files),
                'review_report_sha256':_hash(payload), 'review_report':report,
                'application_authorized':False, 'execution_authorized':False}
    manifest_bytes = _bytes(manifest)
    if len(manifest_bytes) > MAX_ARTIFACT_BYTES:
        raise SafetyError('Bound audit manifest exceeds 2 MB; no decision')
    base = Path(tempfile.gettempdir()).absolute()
    for path in [base, *base.parents]:
        if _reparse(path):
            raise SafetyError('Audit storage base crosses a link')
    base = base.resolve(strict=True)
    if base.is_relative_to(source):
        raise SafetyError('Audit storage must be outside the source repository')
    root = Path(tempfile.mkdtemp(prefix='alfha-review-audit-', dir=base))
    nonce = uuid.uuid4().hex
    (root/'ownership.txt').write_text(nonce, encoding='ascii')
    with (root/'artifact.json').open('xb') as stream:
        stream.write(manifest_bytes)
        stream.flush()
        os.fsync(stream.fileno())
    digest = _hash(manifest_bytes)
    return ReviewAudit(_CONSTRUCTION_KEY, root, root.stat().st_ino, nonce, digest,
                       source, copy.deepcopy(authorized_files), snapshot)


class ReviewAudit:
    def __init__(self, key, root, identity, nonce, digest, source, authorization, snapshot):
        if key is not _CONSTRUCTION_KEY:
            raise SafetyError('Audit handles cannot be restored from serialized records')
        self._root, self._identity, self._nonce = root, identity, nonce
        self._digest, self._source = digest, source
        self._authorization, self._snapshot = authorization, snapshot
        self._used, self._lock = False, threading.Lock()

    @property
    def artifact_path(self):
        return self._root/'artifact.json'

    @property
    def artifact_digest(self):
        return self._digest

    def view(self):
        for path in [self._root, *self._root.parents]:
            if _reparse(path):
                raise SafetyError('Audit storage crosses a link')
        if self._root.stat().st_ino != self._identity:
            raise SafetyError('Audit storage identity changed')
        marker = self._root/'ownership.txt'
        if _reparse(marker) or marker.stat().st_nlink != 1 or marker.read_text() != self._nonce:
            raise SafetyError('Audit ownership mismatch')
        path = self.artifact_path
        if _reparse(path) or path.stat().st_nlink != 1:
            raise SafetyError('Linked audit artifact rejected')
        with path.open('rb') as stream:
            data = stream.read(MAX_ARTIFACT_BYTES + 1)
        if len(data) > MAX_ARTIFACT_BYTES or _hash(data) != self._digest:
            raise SafetyError('Audit artifact was changed')
        return json.loads(data)

    def record(self, decision, *, displayed_digest, notes, acknowledge_review_only):
        with self._lock:
            if self._used:
                raise SafetyError('Audit session already consumed; no replay or resume')
            # Any record attempt consumes this handle, including an invalid/failed attempt.
            self._used = True
            if decision not in ('accept_for_review', 'reject') or acknowledge_review_only is not True:
                raise SafetyError('Require a review-only decision and explicit acknowledgement')
            if not isinstance(notes, str) or not notes.strip() or len(notes) > 4000:
                raise SafetyError('Require nonempty bounded notes acknowledging unresolved requirements')
            manifest = self.view()
            if displayed_digest != self._digest:
                raise SafetyError('Displayed artifact digest mismatch')
            _, current, initial = _observe(self._source, self._authorization)
            if current != self._snapshot or initial != manifest['review_report']['inspected_files']:
                raise SafetyError('Source changed since artifact review')
            # Check again after observation; no source locking or future-state guarantee.
            manifest = self.view()
            if decision == 'accept_for_review' and assessment(manifest['review_report'])['structural_readiness'] != 'ready_for_review':
                raise SafetyError('Structurally incomplete artifacts may be rejected, not accepted')
            event = {'schema_version':1, 'event_id':uuid.uuid4().hex, 'recorded_utc':timestamp(),
                'audit_id':manifest['audit_id'],
                'decision':decision, 'artifact_sha256':self._digest,
                'review_report_sha256':manifest['review_report_sha256'],
                'source_snapshot_sha256':_hash(_bytes(current)), 'source_observed_utc':timestamp(),
                'notes':notes, 'actor_origin':'Explicit caller input; human identity not authenticated',
                'scope':'Review audit only; not task correctness or permission',
                'application_authorized':False, 'execution_authorized':False,
                'resumable':False}
            # Exclusive creation: never overwrite a previous or partial event.
            with (self._root/'decision.json').open('x', encoding='utf-8') as stream:
                stream.write(json.dumps(event, indent=2, allow_nan=False))
                stream.flush()
                os.fsync(stream.fileno())
            return copy.deepcopy(event)

    def prompt(self, input_fn=input, emit=print):
        manifest = self.view()
        report = manifest['review_report']
        displayed = {'audit_id':manifest['audit_id'], 'source_repository':manifest['source_repository'],
            'owner_authorization':manifest['owner_authorization'],
            'task':report['request']['description'], 'starting_commit':report['starting_commit'],
            'combined_diff':report.get('combined_diff'), 'final_files':report['final_files'],
            'candidate_hashes':report['candidate_hashes'], 'validation':report.get('validation'),
            'errors':report.get('errors'), 'assessment':assessment(report),
            'full_artifact_path':str(self.artifact_path)}
        emit('AUDIT ONLY: no source application or execution permission. Unknown correctness remains unknown.')
        emit(json.dumps(displayed, ensure_ascii=True, indent=2))
        emit('Artifact digest: ' + self._digest)
        try:
            response = input_fn('Type accept_for_review DIGEST, reject DIGEST, or cancel: ')
            if response == 'cancel':
                self._used = True
                return None
            fields = response.split(' ')
            if len(fields) != 2:
                self._used = True
                raise SafetyError('Require exact decision and displayed digest')
            notes = input_fn('Review notes and unresolved requirements: ')
            acknowledgement = input_fn('Type review-only to confirm no application/execution permission: ')
            return self.record(fields[0], displayed_digest=fields[1], notes=notes,
                               acknowledge_review_only=acknowledgement == 'review-only')
        except (EOFError, KeyboardInterrupt):
            self._used = True
            return None


def main(argv=None, *, input_fn=input, emit=print):
    """Offline, explicitly scoped audit. Never restores execution authority."""
    import argparse
    from review_report import load_report
    from resource_readiness import check_readiness, workload_guard

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', help='Exact saved interactive report path')
    parser.add_argument('--source', required=True, help='Explicit absolute source repository')
    parser.add_argument('--modify', action='append', default=[], metavar='FILE',
                        help='Authorize inspection and review of modifications to this exact file')
    parser.add_argument('--read', action='append', default=[], metavar='FILE',
                        help='Authorize read-only inspection of this exact file')
    args = parser.parse_args(argv)
    try:
        scope = {}
        for names, operations in ((args.modify, ['read', 'modify']), (args.read, ['read'])):
            for name in names:
                if name in scope:
                    raise SafetyError('Duplicate or overlapping file scope: ' + name)
                scope[name] = list(operations)
        if not scope:
            raise SafetyError('Explicit --modify or --read file scope is required')
        report = load_report(args.report)
        with workload_guard('regression'):
            readiness = check_readiness('regression')
            if readiness.get('ready') is not True:
                raise SafetyError('Resource readiness unavailable or insufficient: ' +
                                  json.dumps(readiness, ensure_ascii=True))
            handle = open_review(report, source_repository=args.source, authorized_files=scope)
            emit('Retained audit artifact: ' + str(handle.artifact_path))
            event = handle.prompt(input_fn=input_fn, emit=emit)
            if event is None:
                emit('Cancelled. No decision recorded; artifact retained. No permissions granted.')
                return 0
            emit('Review-only decision recorded: ' + str(handle.artifact_path.parent/'decision.json'))
            emit('No task-correctness claim, source application or execution permission granted.')
            return 0
    except (SafetyError, OSError, ValueError, TypeError, KeyError, UnicodeError) as exc:
        emit('Cannot record audit: ' + ascii(str(exc)))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
