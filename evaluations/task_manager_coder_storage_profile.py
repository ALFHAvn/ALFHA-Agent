"""One reviewed Coder storage source and fixed inputs; native execution blocked.

Candidate/worker source is data on the host and is never imported or executed here.
"""
import base64
import hashlib
import inspect
import json
from pathlib import Path
import re
from types import MappingProxyType
import uuid

from . import task_manager_profile as reference
from .task_manager_filesystem import check_event
from .execution_backend import exact_json_equal, validate_inspection
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-task-manager-coder-storage-v1'
HASHES = MappingProxyType({'storage.py': '611d8064916f4e8e04bacfb62870cdd49709ec8c7a176f84a380233409216799'})
REFERENCE_SHA256 = '7e83cbb2132acfcb4d9ac21805d167b812fcbc4bba3d0840fbc53132f4f6e2bd'
WORKER = Path(__file__).with_name('task_manager_worker.py')
WORKER_SHA256 = '058799276824daceabe0ba29888d1d87ca2e99ebc1d8cb8b21059d7ef844d3cc'
CASE_FILE = Path(__file__).with_name('focused_persistence_acceptance.json')
CASE_SHA256 = 'e299fd25285570d86a5486d6097c45fbb47069caa76dc0df33d84130a8a60e01'
REFERENCE_SOURCE_SHA256 = '0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02'
_verification = reference._verification
_hash = reference._hash
_strict = reference._strict


def _binding():
    if (hashlib.sha256(Path(reference.__file__).read_bytes()).hexdigest() != REFERENCE_SHA256
            or reference.PROFILE != 'reviewed-task-manager-v1'
            or reference.HASHES.get('storage.py') != REFERENCE_SOURCE_SHA256
            or reference.WORKER != WORKER
            or hashlib.sha256(WORKER.read_bytes()).hexdigest() != WORKER_SHA256
            or hashlib.sha256(CASE_FILE.read_bytes()).hexdigest() != CASE_SHA256):
        raise ValueError('Reviewed reference, worker or case identity changed')


def cases():
    _binding()
    rows = reference.cases()
    encoded = []
    for row in rows:
        value = dict(row)
        fixture = value.pop('fixture')
        value['fixture_b64'] = None if fixture is None else base64.b64encode(fixture).decode('ascii')
        encoded.append(value)
    manifest = json.loads(CASE_FILE.read_bytes())
    if (not exact_json_equal(encoded, manifest['cases']) or len(rows) != 9
            or sum(len(row['ids']) for row in rows) != 11
            or manifest['provider_sha256'] != REFERENCE_SHA256):
        raise ValueError('Fixed storage acceptance changed')
    return rows


def validate_files(files):
    if type(files) is not dict or set(files) != set(HASHES):
        raise ValueError('Require only exact reviewed storage.py')
    source = files['storage.py']
    if (type(source) is not str or len(source.encode()) > 100000
            or hashlib.sha256(source.encode()).hexdigest() != HASHES['storage.py']):
        raise ValueError('Reviewed Coder storage bytes mismatch')
    return dict(files)


def worker_text():
    _binding()
    text = WORKER.read_text(encoding='utf-8')
    for old, new in ((reference.PROFILE, PROFILE), (REFERENCE_SOURCE_SHA256, HASHES['storage.py'])):
        if text.count(old) != 1:
            raise ValueError('Worker binding literal missing or ambiguous')
        text = text.replace(old, new, 1)
    return text


def profile_hash():
    worker_text()
    digest = hashlib.sha256()
    paths = (Path(__file__), Path(reference.__file__), WORKER, CASE_FILE,
             *[Path(__file__).with_name(name) for name in ('task_manager_filesystem.py',
                'execution_backend.py', 'docker_transport.py', 'verify_docker_isolation.py', 'execution_image.json')])
    for path in paths:
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(reference._json(dict(HASHES)).encode())
    digest.update(PINNED_IMAGE.encode())
    return digest.hexdigest()


def _program(request):
    return inspect.getsource(check_event)+'\n'+worker_text()+'\ntask_manager_worker('+repr(request)+')\n'


def build_job(files, case_id):
    files = validate_files(files)
    case = next((row for row in cases() if row['id'] == case_id), None)
    if case is None:
        raise ValueError('Unknown fixed storage case')
    request = {'version': 1, 'profile': PROFILE, 'request_id': uuid.uuid4().hex, 'case_id': case_id,
               'source': files['storage.py'], 'source_sha256': HASHES['storage.py'],
               'fixture_b64': None if case['fixture'] is None else base64.b64encode(case['fixture']).decode('ascii'),
               'ids': case['ids']}
    program = _program(request)
    if len(program.encode()) > 100000:
        raise ValueError('Transport program limit')
    return {'request': request, 'program': program, 'program_sha256': hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256': profile_hash(), 'image': PINNED_IMAGE, 'execution_authorized': False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request', 'program', 'program_sha256', 'profile_sha256', 'image', 'execution_authorized'}:
        raise ValueError('Invalid fixed storage job schema')
    request = job['request']
    if (type(request) is not dict or set(request) != {'version', 'profile', 'request_id', 'case_id', 'source', 'source_sha256', 'fixture_b64', 'ids'}
            or type(request['version']) is not int or request['version'] != 1 or request['profile'] != PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}', request['request_id'])
            or request['source_sha256'] != HASHES['storage.py']):
        raise ValueError('Fixed storage request binding mismatch')
    validate_files({'storage.py': request['source']})
    case = next((row for row in cases() if row['id'] == request['case_id']), None)
    if case is None:
        raise ValueError('Unknown fixed storage case')
    fixture = None if case['fixture'] is None else base64.b64encode(case['fixture']).decode('ascii')
    if request['fixture_b64'] != fixture or not exact_json_equal(request['ids'], case['ids']):
        raise ValueError('Fixed input changed')
    if (job['profile_sha256'] != profile_hash() or job['image'] != PINNED_IMAGE or job['execution_authorized'] is not False
            or type(job['program']) is not str or job['program'] != _program(request)
            or hashlib.sha256(job['program'].encode()).hexdigest() != job['program_sha256']):
        raise ValueError('Job/profile/program changed')
    return case


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False,
            'reason': 'Separate explicit execution approval and one-use runner required'}


def grade(job,raw,before,after):
    """Pure grading; supplied reports are evidence, never execution permission."""
    result={'status':'execution_error','passed':False,'functional_correctness':'not_established'}
    try:
        case=validate_job(job)
        if _verification(before)!=_verification(after):raise ValueError('Isolation identity changed')
        if (type(raw) is not dict or raw.get('status')!='completed' or type(raw.get('exit_status')) is not int
                or raw['exit_status']!=0 or raw.get('timed_out') is not False
                or raw.get('output_truncated') is not False or raw.get('io_incomplete') is not False
                or raw.get('stderr')!='' or type(raw.get('cleanup')) is not dict
                or raw['cleanup'].get('verified_absent') is not True
                or raw['cleanup'].get('status')!='removed' or not raw['cleanup'].get('evidence')
                or raw.get('policy_verification')!=[] or type(raw.get('identity')) is not dict
                or _hash(raw['identity'])!=_hash(before['identity'])
                or type(raw.get('stdout')) is not str or len(raw['stdout'].encode())>65536):
            raise ValueError('Incomplete transport, timeout or cleanup evidence')
        inspection=raw.get('inspection')
        if validate_inspection(inspection,before['identity']['image_id']):
            raise ValueError('Missing or mismatched container inspection')
        config=inspection['Config'];host=inspection['HostConfig'];state=raw.get('container_state')
        if (config.get('Entrypoint')!=['python3'] or config.get('Cmd')!=['-I','-B','-u','-']
                or config.get('WorkingDir')!='/tmp' or config.get('OpenStdin') is not True
                or config.get('Tty') is not False or type(config.get('Env')) is not list
                or host.get('ShmSize')!=1048576 or type(state) is not dict
                or state.get('Running') is not False or state.get('Status')!='exited'
                or type(state.get('ExitCode')) is not int or state['ExitCode']!=0
                or state.get('OOMKilled') is not False):
            raise ValueError('Incomplete command/resource/exit-state evidence')
        frame=_strict(raw['stdout']);request=job['request']
        if (type(frame) is not dict or set(frame)!={'version','profile','request_id','case_id','source_sha256','observations','entries'}
                or type(frame['version']) is not int or frame['version']!=1
                or any(frame[k]!=request[k] for k in ('profile','request_id','case_id','source_sha256'))):
            raise ValueError('Observation identity/schema mismatch')
        rows=frame['observations']
        if type(rows) is not list or len(rows)!=len(case['ids']):raise ValueError('Missing observations')
        entries=frame['entries']
        if (type(entries) is not list or len(entries)>32 or any(type(name) is not str
                or not re.fullmatch(r'tasks\.json|\.tasks-[a-z0-9_-]+\.tmp',name) for name in entries)):
            raise ValueError('Malformed or unscoped directory entries')
        outcomes=[]
        unexpected_errors=[]
        for row in rows:
            if (type(row) is not dict or set(row)!={'returned','error','exists','data_b64'}
                    or type(row['exists']) is not bool or (row['returned'] is not None and type(row['returned']) is not bool)
                    or (row['error'] is not None and (type(row['error']) is not str or len(row['error'])>80))):
                raise ValueError('Malformed storage observation')
            if row['exists']:
                if type(row['data_b64']) is not str or len(row['data_b64'])>22000:raise ValueError('Storage byte limit')
                observed=base64.b64decode(row['data_b64'],validate=True)
                if len(observed)>16384:raise ValueError('Storage byte limit')
            else:
                if row['data_b64'] is not None:raise ValueError('Absent file has bytes')
                observed=None
            expected_return=None if case['error'] else case['id'] in ('complete','repeated','already_complete')
            good=(row['error']==case['error'] and row['returned'] is expected_return)
            if case['unchanged_bytes']:good=good and observed==case['fixture']
            else:
                try:state=_strict(observed.decode('utf-8')) if observed is not None else None
                except (ValueError,UnicodeError):state=None
                good=good and observed is not None and exact_json_equal(state,case['expected'])
            outcomes.append(bool(good))
            if row['error'] is not None and row['error']!=case['error']:unexpected_errors.append(row['error'])
        expected_entries=[] if case['fixture'] is None else ['tasks.json']
        good=all(outcomes) and frame['entries']==expected_entries and type(frame['entries']) is list
        result.update(status='runtime_error' if unexpected_errors else 'passed' if good else 'failed_assertion',passed=good,
            functional_correctness='observed_fixed_case_only',observations=rows,assertions=outcomes,runtime_errors=unexpected_errors)
    except Exception as exc:result['reason']=type(exc).__name__+': '+str(exc)[:500]
    return result
