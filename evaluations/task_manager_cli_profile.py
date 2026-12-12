"""Exact-source CLI job data and grading. No native execution entrypoint."""
import base64
import hashlib
import inspect
import json
from pathlib import Path
import re
import uuid

from . import task_manager_profile as storage_profile
from .task_manager_filesystem import check_event
from .execution_backend import validate_inspection, exact_json_equal
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-task-manager-cli-v1'
HASHES = {'storage.py':'0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02',
          'main.py':'1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c'}
CASE_FILE = Path(__file__).resolve().parents[1] / 'pilots/task_manager/cli_cases.json'
CASE_SHA256 = 'ca138c60e43d65254d27f5afad7aef7eae4f080936658acf52c3cf243445d5d9'
WORKER = Path(__file__).with_name('task_manager_cli_worker.py')


def fixed_cli_inputs():
    """Input-only data, included in the worker; no expected answers."""
    import base64
    import json
    tasks = [{'id':'b','title':'Buy milk','completed':False,'extra':{'priority':2}},
             {'id':'Exact','title':'Keep','completed':False}]
    fixture = base64.b64encode((json.dumps(tasks,indent=2,ensure_ascii=False)+'\n').encode()).decode('ascii')
    def item(commands, data=fixture):
        return {'commands':commands,'fixture_b64':data}
    return {'complete_and_list':item([['complete','b'],['list']]),
            'repeated_completion':item([['complete','b'],['complete','b'],['list']]),
            'missing_id':item([['complete','missing']]),
            'absent_storage':item([['complete','missing']],None),
            'invalid_storage_shape':item([['complete','b']],base64.b64encode(b'{}').decode('ascii'))}


def cases():
    with CASE_FILE.open('rb') as stream:
        data = stream.read(65537)
    if len(data) > 65536 or hashlib.sha256(data).hexdigest() != CASE_SHA256:
        raise ValueError('Fixed CLI case manifest changed')
    rows = storage_profile._strict(data.decode('utf-8'))
    if type(rows) is not list or {r['id'] for r in rows} != set(fixed_cli_inputs()) or len(rows) != 5:
        raise ValueError('Fixed case inventory mismatch')
    for row in rows:
        fixture = row['initial_storage_utf8']
        inputs = {'commands':[c['arguments_after_fixed_file_option'] for c in row['calls']],
                  'fixture_b64':None if fixture is None else base64.b64encode(fixture.encode()).decode('ascii')}
        if not exact_json_equal(inputs,fixed_cli_inputs()[row['id']]):
            raise ValueError('Fixed worker/host inputs differ')
    return rows


def validate_files(files):
    if type(files) is not dict or set(files) != set(HASHES):
        raise ValueError('Only the two reviewed CLI modules are accepted')
    files = dict(files)
    for name, pin in HASHES.items():
        if type(files[name]) is not str or len(files[name].encode()) > 100000 or hashlib.sha256(files[name].encode()).hexdigest() != pin:
            raise ValueError('Reviewed bytes mismatch: '+name)
    return files


def profile_hash():
    digest = hashlib.sha256()
    for path in (Path(__file__),WORKER,CASE_FILE,*[Path(__file__).with_name(n) for n in
                 ('task_manager_profile.py','task_manager_filesystem.py','execution_backend.py',
                  'docker_transport.py','verify_docker_isolation.py','execution_image.json')]):
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(storage_profile._json(HASHES).encode())
    digest.update(PINNED_IMAGE.encode())
    return digest.hexdigest()


def _program(request):
    return (inspect.getsource(check_event)+'\n'+WORKER.read_text(encoding='utf-8')+'\n'+
            inspect.getsource(fixed_cli_inputs)+'\ntask_manager_cli_worker('+repr(request)+')\n')


def build_job(files,case_id):
    files = validate_files(files)
    if not any(row['id']==case_id for row in cases()):
        raise ValueError('Unknown fixed CLI case')
    request = {'version':1,'profile':PROFILE,'request_id':uuid.uuid4().hex,'case_id':case_id,
               'sources':files,'source_hashes':dict(HASHES),**fixed_cli_inputs()[case_id]}
    program = _program(request)
    if len(program.encode()) > 100000:
        raise ValueError('Transport program limit')
    return {'request':request,'program':program,'program_sha256':hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256':profile_hash(),'image':PINNED_IMAGE,'execution_authorized':False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request','program','program_sha256','profile_sha256','image','execution_authorized'}:
        raise ValueError('Invalid CLI job schema')
    request = job['request']
    if (type(request) is not dict or set(request) != {'version','profile','request_id','case_id','sources','source_hashes','fixture_b64','commands'}
            or type(request['version']) is not int or request['version'] != 1 or request['profile'] != PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}',request['request_id'])
            or not exact_json_equal(request['source_hashes'],HASHES)):
        raise ValueError('CLI request identity mismatch')
    validate_files(request['sources'])
    case = next((row for row in cases() if row['id']==request['case_id']),None)
    if case is None or not exact_json_equal({k:request[k] for k in ('commands','fixture_b64')},fixed_cli_inputs()[case['id']]):
        raise ValueError('Fixed CLI argv or fixture changed')
    if (job['profile_sha256'] != profile_hash() or job['image'] != PINNED_IMAGE or job['execution_authorized'] is not False
            or job['program'] != _program(request) or hashlib.sha256(job['program'].encode()).hexdigest() != job['program_sha256']):
        raise ValueError('CLI job/policy/program changed')
    return case


def _transport_evidence(raw,before,after):
    # Reuse unchanged strict isolation identity checks; no retry or transport call.
    if storage_profile._verification(before) != storage_profile._verification(after):
        raise ValueError('Isolation identity changed')
    if (type(raw) is not dict or raw.get('status') != 'completed' or type(raw.get('exit_status')) is not int
            or raw['exit_status'] != 0 or raw.get('timed_out') is not False
            or raw.get('output_truncated') is not False or raw.get('io_incomplete') is not False
            or raw.get('stderr') != '' or type(raw.get('cleanup')) is not dict
            or raw['cleanup'].get('verified_absent') is not True or raw['cleanup'].get('status') != 'removed'
            or not raw['cleanup'].get('evidence') or raw.get('policy_verification') != []
            or type(raw.get('identity')) is not dict or storage_profile._hash(raw['identity']) != storage_profile._hash(before['identity'])
            or type(raw.get('stdout')) is not str or len(raw['stdout'].encode()) > 65536):
        raise ValueError('Incomplete transport, output, timeout or cleanup evidence')
    inspection = raw.get('inspection')
    if validate_inspection(inspection,before['identity']['image_id']):
        raise ValueError('Missing/mismatched container inspection')
    config, host, state = inspection['Config'], inspection['HostConfig'], raw.get('container_state')
    if (config.get('Entrypoint') != ['python3'] or config.get('Cmd') != ['-I','-B','-u','-']
            or config.get('WorkingDir') != '/tmp' or config.get('OpenStdin') is not True
            or config.get('Tty') is not False or type(config.get('Env')) is not list or host.get('ShmSize') != 1048576
            or type(state) is not dict or state.get('Running') is not False or state.get('Status') != 'exited'
            or type(state.get('ExitCode')) is not int or state['ExitCode'] != 0 or state.get('OOMKilled') is not False):
        raise ValueError('Incomplete command/resource/exit-state evidence')


def grade(job,raw,before,after):
    """Host-side pure grader. Supplied evidence cannot authorize execution."""
    result = {'status':'execution_error','passed':False,'functional_correctness':'not_established',
              'policy_decision':'not_established','failure_domain':'job_policy'}
    try:
        case = validate_job(job)
        result['policy_decision'] = 'accepted_exact_sources_and_fixed_inputs'
        result['failure_domain'] = 'runtime_verification'
        _transport_evidence(raw,before,after)
        result['failure_domain'] = 'result_protocol'
        frame = storage_profile._strict(raw['stdout'])
        request = job['request']
        if (type(frame) is not dict or set(frame) != {'version','profile','request_id','case_id','source_hashes','observations','entries'}
                or type(frame['version']) is not int or frame['version'] != 1
                or any(not exact_json_equal(frame[key],request[key]) for key in ('profile','request_id','case_id','source_hashes'))):
            raise ValueError('CLI frame identity/schema mismatch')
        rows = frame['observations']
        if type(rows) is not list or len(rows) != len(case['calls']):
            raise ValueError('Missing CLI observations')
        if type(frame['entries']) is not list or any(type(entry) is not str for entry in frame['entries']):
            raise ValueError('Malformed scratch inventory')
        outcomes, errors = [], []
        for row, expected in zip(rows,case['calls']):
            if (type(row) is not dict or set(row) != {'return_code','stdout','stderr','error','exists','data_b64'}
                    or type(row['exists']) is not bool
                    or (row['return_code'] is not None and type(row['return_code']) is not int)
                    or any(type(row[key]) is not str or len(row[key].encode()) > 8192 for key in ('stdout','stderr'))
                    or (row['error'] is not None and (type(row['error']) is not str or not 1 <= len(row['error']) <= 80))):
                raise ValueError('Malformed CLI observation')
            observed = None
            if row['exists']:
                if type(row['data_b64']) is not str or len(row['data_b64']) > 22000:
                    raise ValueError('Storage observation limit')
                observed = base64.b64decode(row['data_b64'],validate=True)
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
                try: decoded = storage_profile._strict(observed.decode()) if observed is not None else None
                except (ValueError,UnicodeError): decoded = None
                good = good and observed is not None and exact_json_equal(decoded,case['expected_final_json'])
            outcomes.append(bool(good))
            if row['error'] is not None:
                errors.append(row['error'])
        good = all(outcomes) and frame['entries'] == (['tasks.json'] if case['expected_storage_exists'] else [])
        result.update(status='runtime_error' if errors else 'passed' if good else 'failed_assertion',
                      passed=good,functional_correctness='observed_fixed_cli_case_only',
                      assertions=outcomes,runtime_errors=errors,observations=rows,
                      failure_domain='runtime' if errors else None if good else 'functional_assertion')
    except Exception as exc:
        result['reason'] = type(exc).__name__+': '+str(exc)[:500]
    return result


def execute(*args,**kwargs):
    return {'status':'blocked','candidate_executed':False,'execution_authorized':False,
            'reason':'Offline-only CLI profile; separate native execution approval required'}
