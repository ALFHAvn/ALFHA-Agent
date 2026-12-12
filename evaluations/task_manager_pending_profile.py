"""Exact-hash pending-list job data and host grading; native execution blocked."""
import base64
import hashlib
import inspect
import json
from pathlib import Path
import re
import uuid

from . import task_manager_cli_profile as cli_profile
from . import task_manager_profile as storage_profile
from .task_manager_filesystem import check_event
from .execution_backend import exact_json_equal
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-task-manager-pending-cli-v1'
HASHES = {'storage.py': '0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02',
          'main.py': '7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1'}
CASE_FILE = Path(__file__).resolve().parents[1]/'pilots/task_manager/pending_cli_cases.json'
CASE_SHA256 = 'f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678'
WORKER = Path(__file__).with_name('task_manager_cli_worker.py')
BASE_WORKER_SHA256 = 'ef2e587fc91e50ea0bf9f639777c88a2537e600da0845d02053549ac51e7a827'


def fixed_cli_inputs():
    """Reviewed input-only definition injected into the unchanged worker scaffold."""
    import base64
    mixed = '[ {"id":"b","title":" Beta ","completed":false,"extra":{"priority":2}},\n {"id":"a","title":"Alpha","completed":true},\n {"id":"c","title":"Gamma","completed":false} ]\n'
    completed = '[{"id":"a","title":"A","completed":true}]\n'
    def item(fixture, commands):
        return {'fixture_b64': None if fixture is None else base64.b64encode(fixture.encode()).decode('ascii'),
                'commands': commands}
    return {'mixed_pending': item(mixed, [['list','--pending']]),
            'plain_list': item(mixed, [['list']]),
            'all_completed': item(completed, [['list','--pending']]),
            'empty_storage': item(' [ ] \n', [['list','--pending']]),
            'absent_storage': item(None, [['list','--pending']]),
            'malformed_json': item('{', [['list','--pending']]),
            'invalid_shape': item('{}\n', [['list','--pending']]),
            'complete_then_pending': item(mixed, [['complete','b'], ['list','--pending']])}


def cases():
    with CASE_FILE.open('rb') as stream:
        data = stream.read(65537)
    if len(data) > 65536 or hashlib.sha256(data).hexdigest() != CASE_SHA256:
        raise ValueError('Fixed pending case manifest changed')
    rows = storage_profile._strict(data.decode('utf-8'))
    fixed = fixed_cli_inputs()
    if (type(rows) is not list or len(rows) != 8 or any(type(row) is not dict for row in rows)
            or any(type(row.get('id')) is not str for row in rows)
            or len({row['id'] for row in rows}) != 8 or {row['id'] for row in rows} != set(fixed)):
        raise ValueError('Fixed pending case inventory mismatch')
    for row in rows:
        if (set(row) != {'id','initial_storage_utf8','calls','expected_final_json','expected_storage_exists','require_unchanged_bytes'}
                or row['initial_storage_utf8'] is not None and type(row['initial_storage_utf8']) is not str
                or type(row['expected_storage_exists']) is not bool or type(row['require_unchanged_bytes']) is not bool
                or type(row['calls']) is not list or not 1 <= len(row['calls']) <= 2):
            raise ValueError('Fixed pending case schema mismatch')
        for call in row['calls']:
            if (type(call) is not dict or set(call) != {'arguments_after_fixed_file_option','expected_return_code','expected_stdout','expected_stderr'}
                    or type(call['expected_return_code']) is not int
                    or any(type(call[key]) is not str or len(call[key].encode()) > 8192 for key in ('expected_stdout','expected_stderr'))):
                raise ValueError('Fixed pending call schema mismatch')
        fixture = row['initial_storage_utf8']
        inputs = {'commands': [c['arguments_after_fixed_file_option'] for c in row['calls']],
                  'fixture_b64': None if fixture is None else base64.b64encode(fixture.encode()).decode('ascii')}
        if not exact_json_equal(inputs, fixed[row['id']]):
            raise ValueError('Fixed pending worker/host inputs differ')
    return rows


def validate_files(files):
    if type(files) is not dict or set(files) != set(HASHES):
        raise ValueError('Only the two exact reviewed pending CLI modules are accepted')
    for name, pin in HASHES.items():
        if type(files[name]) is not str or len(files[name].encode()) > 100000 or hashlib.sha256(files[name].encode()).hexdigest() != pin:
            raise ValueError('Reviewed pending source bytes mismatch: '+name)
    return dict(files)


def worker_text():
    """Materialize only two reviewed literals; never modify/import the base worker."""
    with WORKER.open('rb') as stream:
        raw = stream.read(100001)
    if len(raw) > 100000 or hashlib.sha256(raw).hexdigest() != BASE_WORKER_SHA256:
        raise ValueError('Reviewed base worker changed')
    text = raw.decode('utf-8')
    replacements = {
        '1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c': HASHES['main.py'],
        'reviewed-task-manager-cli-v1': PROFILE}
    for old, new in replacements.items():
        if text.count(old) != 1:
            raise ValueError('Base worker literal is missing or ambiguous')
        text = text.replace(old, new, 1)
    return text


def profile_hash():
    worker_text()  # Fail closed on base-worker drift before constructing an identity.
    digest = hashlib.sha256()
    paths = (Path(__file__), WORKER, CASE_FILE, *[Path(__file__).with_name(name) for name in
             ('task_manager_cli_profile.py','task_manager_profile.py','task_manager_filesystem.py',
              'execution_backend.py','docker_transport.py','verify_docker_isolation.py','execution_image.json')])
    for path in paths:
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(storage_profile._json(HASHES).encode())
    digest.update(BASE_WORKER_SHA256.encode()+PINNED_IMAGE.encode())
    return digest.hexdigest()


def _program(request):
    return (inspect.getsource(check_event)+'\n'+worker_text()+'\n'+inspect.getsource(fixed_cli_inputs)+
            '\ntask_manager_cli_worker('+repr(request)+')\n')


def build_job(files, case_id):
    files = validate_files(files)
    if type(case_id) is not str or not any(row['id'] == case_id for row in cases()):
        raise ValueError('Unknown fixed pending case')
    request = {'version': 1, 'profile': PROFILE, 'request_id': uuid.uuid4().hex, 'case_id': case_id,
               'sources': files, 'source_hashes': dict(HASHES), **fixed_cli_inputs()[case_id]}
    program = _program(request)
    if len(program.encode()) > 100000:
        raise ValueError('Transport program limit')
    return {'request': request, 'program': program, 'program_sha256': hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256': profile_hash(), 'base_worker_sha256': BASE_WORKER_SHA256,
            'image': PINNED_IMAGE, 'execution_authorized': False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request','program','program_sha256','profile_sha256','base_worker_sha256','image','execution_authorized'}:
        raise ValueError('Invalid pending job schema')
    request = job['request']
    if (type(request) is not dict or set(request) != {'version','profile','request_id','case_id','sources','source_hashes','fixture_b64','commands'}
            or type(request['version']) is not int or request['version'] != 1 or request['profile'] != PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}', request['request_id'])
            or type(request['case_id']) is not str or not exact_json_equal(request['source_hashes'], HASHES)):
        raise ValueError('Pending request identity mismatch')
    validate_files(request['sources'])
    case = next((row for row in cases() if row['id'] == request['case_id']), None)
    if case is None or not exact_json_equal({k: request[k] for k in ('commands','fixture_b64')}, fixed_cli_inputs()[case['id']]):
        raise ValueError('Fixed pending argv or fixture changed')
    if (job['profile_sha256'] != profile_hash() or job['base_worker_sha256'] != BASE_WORKER_SHA256
            or job['image'] != PINNED_IMAGE or job['execution_authorized'] is not False
            or type(job['program']) is not str or job['program'] != _program(request)
            or hashlib.sha256(job['program'].encode()).hexdigest() != job['program_sha256']):
        raise ValueError('Pending job/policy/program changed')
    return case


def grade(job, raw, before, after):
    """Pure host grading of observations; never executes jobs or trusts pass flags."""
    result = {'status': 'execution_error', 'passed': False, 'functional_correctness': 'not_established',
              'policy_decision': 'not_established', 'failure_domain': 'job_policy'}
    try:
        case = validate_job(job)
        result['policy_decision'] = 'accepted_exact_sources_and_fixed_inputs'
        result['failure_domain'] = 'runtime_verification'
        cli_profile._transport_evidence(raw, before, after)
        result['failure_domain'] = 'result_protocol'
        frame = storage_profile._strict(raw['stdout'])
        request = job['request']
        if (type(frame) is not dict or set(frame) != {'version','profile','request_id','case_id','source_hashes','observations','entries'}
                or type(frame['version']) is not int or frame['version'] != 1
                or any(not exact_json_equal(frame[k], request[k]) for k in ('profile','request_id','case_id','source_hashes'))):
            raise ValueError('Pending frame identity/schema mismatch')
        rows = frame['observations']
        if (type(rows) is not list or len(rows) != len(case['calls']) or type(frame['entries']) is not list
                or any(type(entry) is not str for entry in frame['entries'])):
            raise ValueError('Missing/malformed pending observations or inventory')
        outcomes, errors, captured = [], [], 0
        for row, expected in zip(rows, case['calls']):
            if (type(row) is not dict or set(row) != {'return_code','stdout','stderr','error','exists','data_b64'}
                    or type(row['exists']) is not bool
                    or row['return_code'] is not None and type(row['return_code']) is not int
                    or any(type(row[k]) is not str or len(row[k].encode()) > 8192 for k in ('stdout','stderr'))
                    or row['error'] is not None and (type(row['error']) is not str or not 1 <= len(row['error']) <= 80)):
                raise ValueError('Malformed pending observation')
            captured += len(row['stdout'].encode())+len(row['stderr'].encode())
            if captured > 8192:
                raise ValueError('Shared CLI output limit')
            observed = None
            if row['exists']:
                if type(row['data_b64']) is not str or len(row['data_b64']) > 22000:
                    raise ValueError('Storage observation limit')
                observed = base64.b64decode(row['data_b64'], validate=True)
                if len(observed) > 16384:
                    raise ValueError('Storage observation limit')
            elif row['data_b64'] is not None:
                raise ValueError('Absent storage has bytes')
            good = (row['error'] is None and row['return_code'] == expected['expected_return_code']
                    and row['stdout'] == expected['expected_stdout'] and row['stderr'] == expected['expected_stderr']
                    and row['exists'] == case['expected_storage_exists'])
            if case['require_unchanged_bytes']:
                initial = case['initial_storage_utf8']
                good = good and observed == (None if initial is None else initial.encode())
            else:
                try:
                    decoded = storage_profile._strict(observed.decode()) if observed is not None else None
                except (ValueError, UnicodeError):
                    decoded = None
                good = good and observed is not None and exact_json_equal(decoded, case['expected_final_json'])
            outcomes.append(bool(good))
            if row['error'] is not None:
                errors.append(row['error'])
        good = all(outcomes) and frame['entries'] == (['tasks.json'] if case['expected_storage_exists'] else [])
        result.update(status='runtime_error' if errors else 'passed' if good else 'failed_assertion',
                      passed=good, functional_correctness='observed_fixed_cli_case_only', assertions=outcomes,
                      runtime_errors=errors, observations=rows,
                      failure_domain='runtime' if errors else None if good else 'functional_assertion')
    except Exception as exc:
        result['reason'] = type(exc).__name__+': '+str(exc)[:500]
    return result


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False,
            'reason': 'Offline-only exact pending profile; separate native execution approval required'}
