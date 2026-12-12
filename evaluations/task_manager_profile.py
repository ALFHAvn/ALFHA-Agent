"""Exact-source Task Manager job builder and host grader; native execution OFF.

Builds container program text, never imports/executes candidate or worker source.
Only the existing backend may transport a separately authorized future job.
"""
import base64
import copy
import hashlib
import inspect
import json
import re
from pathlib import Path
import time
import threading
import uuid

from .execution_backend import PROBES, ContainerPolicy, exact_json_equal, validate_inspection
from .docker_transport import PINNED_IMAGE, LOCAL_ENDPOINTS
from .task_manager_filesystem import check_event

PROFILE='reviewed-task-manager-v1'
HASHES={'storage.py':'0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02',
 'test_storage.py':'4cdfbc07918b18a9ee66dceb4bb3d37a18d82b127e137f7fb0989717b2ce010c',
 'main.py':'1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c',
 'README.md':'a347ad7baa50b19980fc704c2b0168867e675156e122e3d17339c1aed43998e1'}
WORKER=Path(__file__).with_name('task_manager_worker.py')


def _json(value):return json.dumps(value,sort_keys=True,ensure_ascii=True,allow_nan=False)
def _hash(value):return hashlib.sha256(_json(value).encode()).hexdigest()


def _encoded(value):return json.dumps(value,ensure_ascii=False,indent=2).encode()+b'\n'


def cases():
    tasks=[{'id':'b','title':' Keep spaces ','completed':False,'extra':{'priority':2}},
           {'id':'Exact','title':'Other','completed':False}]
    result=[]
    def add(name,fixture,ids,expected,error=None,unchanged_bytes=False):
        result.append({'id':name,'fixture':fixture,'ids':ids,'expected':expected,
            'error':error,'unchanged_bytes':unchanged_bytes})
    done=copy.deepcopy(tasks);done[0]['completed']=True
    add('complete',_encoded(tasks),['b'],done)
    add('repeated',_encoded(tasks),['b','b','b'],done)
    add('already_complete',_encoded(done),['b'],done)
    add('missing',_encoded(tasks),['missing'],tasks,unchanged_bytes=True)
    add('case_sensitive',_encoded(tasks),['exact'],tasks,unchanged_bytes=True)
    add('empty',b'[]\n',['missing'],[],unchanged_bytes=True)
    add('absent',None,['missing'],None,unchanged_bytes=True)
    add('invalid_json',b'{',['missing'],None,error='ValueError',unchanged_bytes=True)
    add('invalid_shape',b'{}',['missing'],None,error='ValueError',unchanged_bytes=True)
    return result


def validate_files(files):
    if type(files) is not dict:raise ValueError('Exact reviewed file set required')
    files=dict(files)
    if set(files)!=set(HASHES):raise ValueError('Exact reviewed file set required')
    for name,expected in HASHES.items():
        source=files[name]
        if type(source) is not str or len(source.encode())>100000 or hashlib.sha256(source.encode()).hexdigest()!=expected:
            raise ValueError('Reviewed bytes mismatch: '+name)
    return dict(files)


def profile_hash():
    paths=[Path(__file__),WORKER,*[Path(__file__).with_name(name) for name in
        ('task_manager_filesystem.py','execution_backend.py','docker_transport.py','verify_docker_isolation.py','execution_image.json')]]
    digest=hashlib.sha256()
    for path in paths:digest.update(path.name.encode()+path.read_bytes())
    digest.update(_json(HASHES).encode());digest.update(PINNED_IMAGE.encode())
    return digest.hexdigest()


def build_job(files,case_id):
    files=validate_files(files)
    case=next((case for case in cases() if case['id']==case_id),None)
    if case is None:raise ValueError('Unknown fixed Task Manager case')
    request={'version':1,'profile':PROFILE,'request_id':uuid.uuid4().hex,'case_id':case_id,
        'source':files['storage.py'],'source_sha256':HASHES['storage.py'],
        'fixture_b64':None if case['fixture'] is None else base64.b64encode(case['fixture']).decode('ascii'),
        'ids':case['ids']}
    program=_program(request)
    if len(program.encode())>100000:raise ValueError('Transport program limit')
    return {'request':request,'program':program,'program_sha256':hashlib.sha256(program.encode()).hexdigest(),
        'profile_sha256':profile_hash(),'image':PINNED_IMAGE,'execution_authorized':False}


def _program(request):
    return inspect.getsource(check_event)+'\n'+WORKER.read_text(encoding='utf-8')+'\ntask_manager_worker('+repr(request)+')\n'


def validate_job(job):
    if type(job) is not dict or set(job)!={'request','program','program_sha256','profile_sha256','image','execution_authorized'}:
        raise ValueError('Invalid fixed job schema')
    request=job['request']
    if (type(request) is not dict or set(request)!={'version','profile','request_id','case_id','source','source_sha256','fixture_b64','ids'}
            or type(request['version']) is not int or request['version']!=1 or request['profile']!=PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}',request['request_id'])
            or type(request['source']) is not str or hashlib.sha256(request['source'].encode()).hexdigest()!=HASHES['storage.py']
            or request['source_sha256']!=HASHES['storage.py']):
        raise ValueError('Fixed source/request binding mismatch')
    case=next((c for c in cases() if c['id']==request['case_id']),None)
    if case is None:raise ValueError('Unknown fixed case')
    fixture=None if case['fixture'] is None else base64.b64encode(case['fixture']).decode('ascii')
    if request['fixture_b64']!=fixture or not exact_json_equal(request['ids'],case['ids']):
        raise ValueError('Fixed vector input changed')
    if (job['profile_sha256']!=profile_hash() or job['image']!=PINNED_IMAGE or job['execution_authorized'] is not False
            or job['program']!=_program(request) or hashlib.sha256(job['program'].encode()).hexdigest()!=job['program_sha256']):
        raise ValueError('Job/profile/transport program changed')
    return case


def _unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate observation field')
        result[key]=value
    return result


def _strict(text):
    return json.loads(text,object_pairs_hook=_unique,
        parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Non-finite observation')))


def _verification(report):
    if type(report) is not dict or report.get('verified') is not True:raise ValueError('Isolation not verified')
    checks=report.get('security_checks')
    current=report.get('current_verification')
    if (type(checks) is not dict or set(checks)!=set(PROBES)
            or any(type(v) is not dict or v.get('status')!='passed' or not v.get('evidence') for v in checks.values())
            or type(current) is not dict or current.get('status')!='passed'
            or current.get('identity_differences')!=[] or not report.get('identity')
            or current.get('observed_identity')!=report['identity']):
        raise ValueError('Incomplete current isolation evidence')
    identity=report['identity']
    required={'endpoint','daemon_id','server_version','kernel','cgroup_version','image','image_id',
        'docker_cli','policy','policy_validator_sha256','transport_sha256'}
    if (type(identity) is not dict or identity.get('image')!=PINNED_IMAGE
            or not required<=set(identity) or identity.get('endpoint') not in LOCAL_ENDPOINTS
            or any(type(identity.get(k)) is not str or not identity[k] for k in ('daemon_id','server_version','kernel','docker_cli'))
            or str(identity.get('cgroup_version'))!='2'
            or type(identity.get('image_id')) is not str or not re.fullmatch('sha256:[0-9a-f]{64}',identity['image_id'])
            or not exact_json_equal(identity.get('policy'),ContainerPolicy().plan(PINNED_IMAGE))
            or _hash(current['observed_identity'])!=_hash(identity)):
        raise ValueError('Image/policy evidence mismatch')
    for key,filename in (('policy_validator_sha256','execution_backend.py'),('transport_sha256','docker_transport.py')):
        if identity[key]!=hashlib.sha256(Path(__file__).with_name(filename).read_bytes()).hexdigest():
            raise ValueError('Transport/policy source changed')
    probe_hash=hashlib.sha256(Path(__file__).with_name('verify_docker_isolation.py').read_bytes()).hexdigest()
    if (report.get('probe_runner_sha256')!=probe_hash or current.get('probe_source_sha256')!=probe_hash
            or report.get('identity_unchanged') is not True
            or _hash(report.get('identity_after'))!=_hash(identity)):
        raise ValueError('Incomplete probe/source identity evidence')
    return _hash(identity)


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


class MockPermit:
    """In-memory simulation only. Cannot authorize any native backend."""
    def __init__(self,job,clock=time.monotonic):
        validate_job(job)
        self.binding=_hash(job);self.profile=profile_hash();self.created=clock();self.used=False;self.clock=clock
        self.lock=threading.Lock()


def simulate(job,raw,before,after,permit=None):
    """No transport invocation. Native execution is deliberately not wired here."""
    if type(permit) is not MockPermit:return {'status':'blocked','reason':'Explicit mock-only permit required','candidate_executed':False}
    with permit.lock:
        if permit.used:return {'status':'blocked','reason':'Mock permit consumed','candidate_executed':False}
        permit.used=True
    try:
        if permit.profile!=profile_hash() or permit.binding!=_hash(job) or not 0<=permit.clock()-permit.created<=60:
            raise ValueError('Stale/mismatched mock permit')
        outcome=grade(job,raw,before,after)
    except Exception as exc:outcome={'status':'blocked','reason':str(exc)}
    outcome['evidence_origin']='mock_only'
    outcome['functional_correctness']='not_measured_mock_only'
    return {'mode':'mock_only','status':'blocked' if outcome.get('status')=='blocked' else 'mock_completed',
        'candidate_executed':False,'authorization_expired':True,'simulated_grade':outcome}


def execute(*args,**kwargs):
    return {'status':'blocked','candidate_executed':False,'execution_authorized':False,
        'reason':'Offline-only implementation: separate execution approval and reviewed one-use runner required'}
