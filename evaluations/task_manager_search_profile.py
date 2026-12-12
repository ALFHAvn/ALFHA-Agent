"""Exact Codex-assisted search draft, fixed CLI inputs and host grading; execution OFF."""
import base64
import copy
import hashlib
import inspect
from pathlib import Path
import re
from types import MappingProxyType
import uuid

from . import task_manager_pending_profile as reference
from . import task_manager_cli_profile as cli_profile
from . import task_manager_profile as storage_profile
from .task_manager_filesystem import check_event
from .execution_backend import exact_json_equal
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-task-manager-search-assisted-v1'
HASHES = MappingProxyType({
    'main.py': 'ec8f4eadbb8b00605b692db384010c8cefb339e89bedf5643a791f924d3770de',
    'storage.py': '0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02'})
CASE_FILE = Path(__file__).resolve().parents[1]/'pilots/task_manager/search_acceptance.json'
CASE_SHA256 = '3e8648cca08f5a382f217839f64a0a4834ee528a96201934c8d34eb953c0a7b1'
PENDING_SHA256 = 'f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678'
REFERENCE_SHA256 = '34393eeec224baa10900ffe44a2b3efb89cfa09218382823dc605bf95ade980d'
CLI_SHA256 = 'e3b17c52be026831487c5a1dcbd5455969c5934e77bd3d4d2684bbdfb2ed1ecf'
WORKER = Path(__file__).with_name('task_manager_cli_worker.py')
BASE_WORKER_SHA256 = 'ef2e587fc91e50ea0bf9f639777c88a2537e600da0845d02053549ac51e7a827'
REFERENCE_MAIN_SHA256 = '7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1'


def _case_bytes():
    with CASE_FILE.open('rb') as stream:
        data = stream.read(65537)
    if len(data) > 65536 or hashlib.sha256(data).hexdigest() != CASE_SHA256:
        raise ValueError('Fixed search acceptance changed')
    return data


def _binding():
    _case_bytes()
    if (hashlib.sha256(Path(reference.__file__).read_bytes()).hexdigest() != REFERENCE_SHA256
            or hashlib.sha256(Path(cli_profile.__file__).read_bytes()).hexdigest() != CLI_SHA256
            or reference.HASHES != {'main.py': REFERENCE_MAIN_SHA256, 'storage.py': HASHES['storage.py']}
            or reference.PROFILE != 'reviewed-task-manager-pending-cli-v1'
            or reference.CASE_SHA256 != PENDING_SHA256 or reference.WORKER != WORKER
            or reference.BASE_WORKER_SHA256 != BASE_WORKER_SHA256):
        raise ValueError('Reviewed search/reference identity changed')


def cases():
    _binding()
    data = storage_profile._strict(_case_bytes().decode('utf-8'))
    if data['existing_pending_cases_sha256'] != PENDING_SHA256 or len(data['new_cases']) != 9:
        raise ValueError('Fixed search case inventory changed')
    rows = []
    common = {'id', 'initial_storage_utf8', 'arguments_after_fixed_file_option', 'oracle',
              'expected_return_code', 'expected_stderr', 'require_unchanged_bytes'}
    for row in data['new_cases']:
        if type(row) is not dict:
            raise ValueError('Invalid fixed search case schema')
        extra = {'expected_stdout'} if row.get('oracle') == 'fixed_output' else {
            'stdout_pattern', 'expected_existing_tasks', 'expected_appended_fields', 'id_rule'}
        if (type(row) is not dict or set(row) != common | extra
                or row['oracle'] not in ('fixed_output', 'add_consistent_uuid')
                or type(row['id']) is not str or type(row['expected_return_code']) is not int
                or type(row['expected_stderr']) is not str or type(row['require_unchanged_bytes']) is not bool
                or row['initial_storage_utf8'] is not None and type(row['initial_storage_utf8']) is not str
                or type(row['arguments_after_fixed_file_option']) is not list
                or any(type(arg) is not str for arg in row['arguments_after_fixed_file_option'])):
            raise ValueError('Invalid fixed search case schema')
        case = {'id': 'search:'+row['id'], 'oracle': row['oracle'],
                'initial_storage_utf8': row['initial_storage_utf8'],
                'calls': [{key: row.get(key) for key in ('arguments_after_fixed_file_option',
                    'expected_return_code', 'expected_stdout', 'expected_stderr')}],
                'expected_storage_exists': row['initial_storage_utf8'] is not None or row['oracle'] == 'add_consistent_uuid',
                'require_unchanged_bytes': row['require_unchanged_bytes'], 'expected_final_json': None}
        if row['oracle'] == 'add_consistent_uuid':
            case.update({key: copy.deepcopy(row[key]) for key in ('stdout_pattern', 'expected_existing_tasks', 'expected_appended_fields')})
        rows.append(case)
    for row in reference.cases():
        item = copy.deepcopy(row); item['id'] = 'pending:'+row['id']; item['oracle'] = 'fixed_output'
        rows.append(item)
    if len(rows) != 17 or len({r['id'] for r in rows}) != 17 or sum(len(r['calls']) for r in rows) != 18:
        raise ValueError('Fixed combined case/call inventory changed')
    return rows


def fixed_cli_inputs():
    return {row['id']: {'commands': [call['arguments_after_fixed_file_option'] for call in row['calls']],
            'fixture_b64': None if row['initial_storage_utf8'] is None else
                base64.b64encode(row['initial_storage_utf8'].encode()).decode('ascii')} for row in cases()}


def validate_files(files):
    if type(files) is not dict or set(files) != set(HASHES):
        raise ValueError('Only exact assisted main.py and unchanged storage.py are accepted')
    for name, pin in HASHES.items():
        if type(files[name]) is not str or len(files[name].encode()) > 100000 or hashlib.sha256(files[name].encode()).hexdigest() != pin:
            raise ValueError('Reviewed assisted bytes mismatch: '+name)
    return {name: files[name] for name in HASHES}


def worker_text():
    _binding()
    text = reference.worker_text()
    for old, new in ((REFERENCE_MAIN_SHA256, HASHES['main.py']), (reference.PROFILE, PROFILE)):
        if text.count(old) != 1:
            raise ValueError('Worker identity literal missing or ambiguous')
        text = text.replace(old, new, 1)
    return text


def profile_hash():
    worker_text()
    digest = hashlib.sha256()
    for path in (Path(__file__), CASE_FILE, reference.CASE_FILE, WORKER, Path(reference.__file__),
                 *[Path(__file__).with_name(name) for name in ('task_manager_cli_profile.py',
                    'task_manager_profile.py', 'task_manager_filesystem.py', 'execution_backend.py',
                    'docker_transport.py', 'verify_docker_isolation.py', 'execution_image.json')]):
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(storage_profile._json(dict(HASHES)).encode()+PINNED_IMAGE.encode())
    return digest.hexdigest()


def _program(request):
    # Only fixed input fixtures/argv enter the worker, never expected results or regex.
    inputs = 'def fixed_cli_inputs():\n    return '+repr(fixed_cli_inputs())+'\n'
    return inspect.getsource(check_event)+'\n'+worker_text()+'\n'+inputs+'\ntask_manager_cli_worker('+repr(request)+')\n'


def build_job(files, case_id):
    files = validate_files(files)
    if type(case_id) is not str or case_id not in fixed_cli_inputs():
        raise ValueError('Unknown fixed namespaced search/pending case')
    request = {'version': 1, 'profile': PROFILE, 'request_id': uuid.uuid4().hex, 'case_id': case_id,
               'sources': files, 'source_hashes': dict(HASHES), **fixed_cli_inputs()[case_id]}
    program = _program(request)
    if len(program.encode()) > 100000:
        raise ValueError('Program exceeds transport limit')
    return {'request': request, 'program': program, 'program_sha256': hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256': profile_hash(), 'base_worker_sha256': BASE_WORKER_SHA256,
            'image': PINNED_IMAGE, 'execution_authorized': False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request', 'program', 'program_sha256', 'profile_sha256', 'base_worker_sha256', 'image', 'execution_authorized'}:
        raise ValueError('Invalid assisted search job schema')
    request = job['request']
    if (type(request) is not dict or set(request) != {'version', 'profile', 'request_id', 'case_id', 'sources', 'source_hashes', 'fixture_b64', 'commands'}
            or type(request['version']) is not int or request['version'] != 1 or request['profile'] != PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}', request['request_id'])
            or type(request['case_id']) is not str or not exact_json_equal(request['source_hashes'], dict(HASHES))):
        raise ValueError('Search request identity mismatch')
    validate_files(request['sources'])
    case = next((row for row in cases() if row['id'] == request['case_id']), None)
    if case is None or not exact_json_equal({key: request[key] for key in ('commands', 'fixture_b64')}, fixed_cli_inputs()[case['id']]):
        raise ValueError('Fixed search inputs changed')
    if (job['profile_sha256'] != profile_hash() or job['base_worker_sha256'] != BASE_WORKER_SHA256
            or job['image'] != PINNED_IMAGE or job['execution_authorized'] is not False
            or type(job['program']) is not str or len(job['program'].encode()) > 100000
            or job['program'] != _program(request) or hashlib.sha256(job['program'].encode()).hexdigest() != job['program_sha256']):
        raise ValueError('Search job/program/policy changed')
    return case


def _add_matches(row, observed, case):
    if (row['error'] is not None or row['return_code'] != case['calls'][0]['expected_return_code']
            or row['stderr'] != case['calls'][0]['expected_stderr'] or not row['exists'] or observed is None):
        return False
    match = re.fullmatch(case['stdout_pattern'], row['stdout'])
    if match is None:
        return False
    identifier = match.group(1)
    if identifier in {task['id'] for task in case['expected_existing_tasks']}:
        return False
    expected = copy.deepcopy(case['expected_existing_tasks']) + [{'id': identifier, **case['expected_appended_fields']}]
    try:
        return exact_json_equal(storage_profile._strict(observed.decode('utf-8')), expected)
    except (ValueError, UnicodeError):
        return False


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False,
            'reason': 'Offline exact assisted binding; separate native execution approval required'}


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
            if case['oracle'] == 'add_consistent_uuid':
                good = _add_matches(row, observed, case)
            else:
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
