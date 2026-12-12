"""Offline-only, one-use region resolution. No model, filesystem or staging API.

Trusted callers supply guarded snapshots; this pure module cannot establish their
authenticity. Resolved contents are data, never permission to write a repository.
"""
import copy
import hashlib
import json
import threading
import uuid

from coding_workflow import validate_request
from git_checkpoints import SafetyError, MAX_FILE_BYTES
from multi_file_tasks import _text
from proposal_protocol import (strict_json, validate_changes, proposal_schema,
                               _line_text, MAX_OPERATIONS, ProposalValidationError)

_KEY = object()


def _digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False).encode()
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise SafetyError('Require serializable snapshot data') from exc
    return hashlib.sha256(raw).hexdigest()


def _contents(request, contents):
    if not isinstance(contents, dict) or set(contents) != set(request['authorized_files']):
        raise SafetyError('Require exact authorized file contents')
    for text in contents.values():
        if not isinstance(text, str):
            raise SafetyError('Require existing text files')
        try:
            raw = text.encode('utf-8')
        except UnicodeError as exc:
            raise SafetyError('Require UTF-8 text') from exc
        if len(raw) > MAX_FILE_BYTES:
            raise SafetyError('File exceeds existing size limit')
        _text(raw)


def prepare_regions(request, contents, source_snapshot, selections):
    """Bind explicit ranges to caller-provided, already guarded source data."""
    request = copy.deepcopy(validate_request(request))
    proposal_schema(request, allow_line_arrays=True)
    contents = copy.deepcopy(contents)
    _contents(request, contents)
    if not isinstance(source_snapshot, dict) or not isinstance(source_snapshot.get('head'), str) or not source_snapshot['head']:
        raise SafetyError('Require the complete caller-observed source snapshot')
    if not isinstance(selections, list) or not 1 <= len(selections) <= MAX_OPERATIONS:
        raise SafetyError('Require one to six explicit regions')
    regions, names = {}, set()
    nonce = uuid.uuid4().hex
    for selection in selections:
        if not isinstance(selection, dict) or set(selection) != {'filename', 'start_line', 'end_line'}:
            raise SafetyError('Require exactly filename, start_line and end_line')
        name, start, end = (selection[k] for k in ('filename', 'start_line', 'end_line'))
        if not isinstance(name, str) or name not in request['authorized_files'] or name in names:
            raise SafetyError('Require distinct exact authorized filenames')
        if set(request['authorized_files'][name]) != {'read', 'modify'}:
            raise SafetyError('Region requires explicit read/modify permission')
        lines = contents[name].split('\n')
        if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(lines):
            raise SafetyError('Require in-bounds integer inclusive line ranges')
        target_lines = lines[start - 1:end]
        old = _line_text(target_lines, 'selected lines')
        if not old or contents[name].count(old) != 1:
            raise SafetyError('Region target must be nonempty and match exactly once')
        offset = sum(len(line) + 1 for line in lines[:start - 1])
        region_id = nonce + '-' + uuid.uuid4().hex
        regions[region_id] = {**selection, 'old_lines': target_lines, 'offset': offset,
            'target_sha256': hashlib.sha256(old.encode()).hexdigest()}
        names.add(name)
    required = request.get('required_changed_files', [n for n, ops in request['authorized_files'].items() if 'modify' in ops])
    if not set(required) <= names:
        raise SafetyError('Selections must cover every required changed file')
    manifest = {'protocol': 'selected-regions-v3-offline', 'nonce': nonce,
        'request': request, 'source_snapshot': copy.deepcopy(source_snapshot),
        'file_hashes': {n: hashlib.sha256(t.encode()).hexdigest() for n, t in contents.items()},
        'regions': regions}
    return RegionSession(_KEY, manifest, contents)


class RegionSession:
    def __init__(self, key, manifest, contents):
        if key is not _KEY:
            raise SafetyError('Prepare a fresh offline region session; no load/resume')
        self._manifest = copy.deepcopy(manifest)
        self._digest = _digest(manifest)
        self._contents = copy.deepcopy(contents)
        self._used = False
        self._lock = threading.Lock()
        self._event = {'status': 'prepared', 'budget': MAX_OPERATIONS, 'budget_used': 0,
            'manifest_sha256': self._digest, 'application_authorized': False,
            'execution_authorized': False, 'staging_performed': False}

    def view(self):
        if _digest(self._manifest) != self._digest:
            raise SafetyError('Region manifest changed')
        return copy.deepcopy(self._manifest)

    def report(self):
        return {**copy.deepcopy(self._event), 'consumed': self._used}

    def cancel(self):
        with self._lock:
            if self._used:
                raise SafetyError('Session already consumed')
            self._used = True
            self._event['status'] = 'cancelled'

    def resolve(self, response, *, current_contents, current_snapshot):
        with self._lock:
            if self._used:
                raise SafetyError('Session already consumed; no replay or retry')
            self._used = True
            self._event.update(status='rejected', budget_used=1)
            try:
                current_contents = copy.deepcopy(current_contents)
                current_snapshot = copy.deepcopy(current_snapshot)
                manifest = self.view()
                if current_snapshot != manifest['source_snapshot'] or current_contents != self._contents:
                    raise SafetyError('Source or staging data is stale')
                if any(hashlib.sha256(t.encode()).hexdigest() != manifest['file_hashes'][n]
                       for n, t in self._contents.items()):
                    raise SafetyError('Retained source contents changed')
                document = strict_json(response)
                if (not isinstance(document, dict) or set(document) != {'version', 'changes'}
                        or type(document['version']) is not int or document['version'] != 3
                        or not isinstance(document['changes'], list) or not document['changes']):
                    raise SafetyError('Require version=3 and a nonempty changes array')
                changes = document['changes']
                self._event.update(requested_operations=len(changes), budget_used=min(len(changes), MAX_OPERATIONS))
                if len(changes) > MAX_OPERATIONS:
                    raise SafetyError('Batch exceeds six-operation budget')
                prepared, seen = [], set()
                for change in changes:
                    if (not isinstance(change, dict) or set(change) != {'operation', 'region_id', 'new_lines'}
                            or change['operation'] != 'replace_region' or not isinstance(change['region_id'], str)):
                        raise SafetyError('Require exactly replace_region, region_id and new_lines')
                    region_id = change['region_id']
                    if region_id not in manifest['regions'] or region_id in seen:
                        raise SafetyError('Unknown, repeated or cross-session region ID')
                    region = manifest['regions'][region_id]
                    name, old = region['filename'], '\n'.join(region['old_lines'])
                    current = current_contents[name]
                    if (current[region['offset']:region['offset'] + len(old)] != old
                            or hashlib.sha256(old.encode()).hexdigest() != region['target_sha256']):
                        raise SafetyError('Region bytes or offsets changed')
                    try:
                        replacement = _line_text(change['new_lines'], 'new_lines')
                    except ProposalValidationError as exc:
                        raise ProposalValidationError({**exc.diagnostic, 'filename': name,
                            'region_id': region_id, 'start_line': region['start_line'],
                            'end_line': region['end_line'],
                            'message': f'{name} lines {region["start_line"]}-{region["end_line"]}: '
                                + exc.diagnostic['message']}) from exc
                    if replacement == old:
                        raise ProposalValidationError({
                            'code': 'unchanged_region', 'filename': name, 'region_id': region_id,
                            'start_line': region['start_line'], 'end_line': region['end_line'],
                            'field': 'new_lines', 'batch_applied': False,
                            'message': (f'{name} lines {region["start_line"]}-{region["end_line"]}: '
                                'replacement must change it: new_lines exactly reproduces the selected source. '
                                'No changes from this batch were applied; the requested correction remains unimplemented. '
                                'Provide changed replacement lines. Use new_lines=[] only if the task authorizes '
                                'removing the selected text. No repair or retry was performed; this feedback '
                                'grants no new request or edit permission.')})
                    prepared.append({'operation': 'replace_lines', 'filename': name,
                        'old_lines': region['old_lines'], 'new_lines': change['new_lines']})
                    seen.add(region_id)
                # Reuse exact-match, argument, no-op, text and result-size checks.
                resolved = validate_changes(prepared, manifest['request']['authorized_files'], current_contents,
                                            allow_line_arrays=True)
                required = manifest['request'].get('required_changed_files',
                    [n for n, ops in manifest['request']['authorized_files'].items() if 'modify' in ops])
                missing = [name for name in required if name not in resolved]
                self._event.update(status='resolved_data_only', resolved_paths=list(resolved),
                    missing_required_changes=missing, task_complete=False)
                return copy.deepcopy(resolved)
            except BaseException as exc:
                if isinstance(exc, ProposalValidationError):
                    self._event['diagnostic'] = copy.deepcopy(exc.diagnostic)
                self._event['error'] = type(exc).__name__ + ': ' + str(exc)[:500]
                raise
