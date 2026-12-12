"""Exact rename job data and host grading only. No native execution entry point."""
import base64
import copy
import hashlib
import inspect
import json
from pathlib import Path
import re
from types import MappingProxyType
import uuid
from . import task_manager_cli_profile as cli_profile
from . import task_manager_profile as storage_profile
from .task_manager_filesystem import check_event
from .execution_backend import exact_json_equal
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-task-manager-rename-v1'
HASHES = MappingProxyType({'storage.py':'d5494c37c12d85b906b02d178758586097059ae24bf429a0800640d191fbfb5e',
    'main.py':'3b5937ef8379083bfc8507f4364345e05c57fe0beb36592cbd25a48f8667b3dd'})
CASE_FILE = Path(__file__).resolve().parents[1]/'pilots/task_manager/rename/acceptance.json'
CASE_HASH = '67e2d57cee02b13d6880381ce919258a417812cb4043e790899b7ea68f06f946'
CLI_WORKER = Path(__file__).with_name('task_manager_cli_worker.py')
FAULT_WORKER = Path(__file__).with_name('task_manager_rename_fault_worker.py')
EXECUTION_ENABLED = False
DEPENDENCIES = {'task_manager_cli_profile.py': 'e3b17c52be026831487c5a1dcbd5455969c5934e77bd3d4d2684bbdfb2ed1ecf', 'task_manager_cli_worker.py': 'ef2e587fc91e50ea0bf9f639777c88a2537e600da0845d02053549ac51e7a827', 'task_manager_profile.py': '7e83cbb2132acfcb4d9ac21805d167b812fcbc4bba3d0840fbc53132f4f6e2bd', 'task_manager_filesystem.py': '06e65f87c7cd6c3b2e872332802738fbe9c1bc9b2535f2ce84f97483eaadd872'}


def _binding():
    for name,pin in DEPENDENCIES.items():
        if hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()!=pin:
            raise ValueError('Rename dependency changed: '+name)
    data=CASE_FILE.read_bytes()
    if len(data)>65536 or hashlib.sha256(data).hexdigest()!=CASE_HASH:
        raise ValueError('Fixed rename acceptance changed')
    return storage_profile._strict(data.decode('utf-8'))


def cases():
    data=_binding()
    rows=copy.deepcopy(data['cases'])
    for row in rows:row['kind']='cli'
    fault=copy.deepcopy(data['required_api_checks'][0]);fault['kind']='save_error'
    rows.append(fault)
    if (len(rows)!=11 or len({r['id'] for r in rows})!=11
            or sum(len(r['calls']) for r in rows if r['kind']=='cli')!=11):
        raise ValueError('Rename case inventory mismatch')
    return rows


def fixed_inputs():
    rows={}
    for case in cases():
        if case['kind']=='cli':
            fixture=case['initial_storage_utf8'];commands=[c['args'] for c in case['calls']]
        else:
            fixture=storage_profile._json(case['initial_json'])+'\n'
            commands=[['rename',case['task_id'],case['new_title']]]
        rows[case['id']]={'commands':commands,'fixture_b64':None if fixture is None else base64.b64encode(fixture.encode()).decode('ascii')}
    return rows


def validate_files(files):
    if type(files) is not dict or set(files)!=set(HASHES):
        raise ValueError('Only exact rename main.py/storage.py are authorized')
    for name,pin in HASHES.items():
        if type(files[name]) is not str or len(files[name].encode())>100000 or hashlib.sha256(files[name].encode()).hexdigest()!=pin:
            raise ValueError('Rename source hash mismatch: '+name)
    return {name:files[name] for name in HASHES}


def worker_text(kind):
    _binding()
    if kind=='save_error':return FAULT_WORKER.read_text(encoding='utf-8')
    if kind!='cli':raise ValueError('Unsupported rename observer')
    text=CLI_WORKER.read_bytes().decode('utf-8')
    replacements={'0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02':HASHES['storage.py'],
        '1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c':HASHES['main.py'],
        'reviewed-task-manager-cli-v1':PROFILE}
    for old,new in replacements.items():
        if text.count(old)!=1:raise ValueError('Ambiguous/missing base worker literal')
        text=text.replace(old,new,1)
    return text


def _program(request):
    known=cases();case=next(c for c in known if c['id']==request['case_id']);kind=case['kind']
    allowed={c['id'] for c in known if c['kind']==kind}
    inputs={k:v for k,v in fixed_inputs().items() if k in allowed}
    prefix=inspect.getsource(check_event)+'\n'
    if kind=='cli':
        return prefix+worker_text(kind)+'\ndef fixed_cli_inputs():\n    return '+repr(inputs)+'\ntask_manager_cli_worker('+repr(request)+')\n'
    return (prefix+'\nRENAME_HASHES='+repr(dict(HASHES))+'\nRENAME_PROFILE='+repr(PROFILE)
        +'\nFIXED_FAULT_INPUT='+repr(inputs)+'\n'+worker_text(kind)+'\nrename_fault_worker('+repr(request)+')\n')


def profile_hash():
    _binding();digest=hashlib.sha256()
    for path in (Path(__file__),CASE_FILE,FAULT_WORKER,*[Path(__file__).with_name(n) for n in
            (*DEPENDENCIES,'execution_backend.py','docker_transport.py','verify_docker_isolation.py','execution_image.json')]):
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(PINNED_IMAGE.encode())
    return digest.hexdigest()


def build_job(files,case_id):
    files=validate_files(files)
    if type(case_id) is not str or case_id not in fixed_inputs():raise ValueError('Unknown fixed rename case')
    request={'version':1,'profile':PROFILE,'request_id':uuid.uuid4().hex,'case_id':case_id,
             'sources':files,'source_hashes':dict(HASHES),**fixed_inputs()[case_id]}
    program=_program(request)
    if len(program.encode())>100000:raise ValueError('Rename program exceeds input limit')
    return {'request':request,'program':program,'program_sha256':hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256':profile_hash(),'image':PINNED_IMAGE,'execution_authorized':False}


def validate_job(job):
    if type(job) is not dict or set(job)!={'request','program','program_sha256','profile_sha256','image','execution_authorized'}:
        raise ValueError('Incomplete rename job')
    req=job['request']
    if (type(req) is not dict or set(req)!={'version','profile','request_id','case_id','sources','source_hashes','fixture_b64','commands'}
            or type(req['version']) is not int or req['version']!=1 or req['profile']!=PROFILE
            or type(req['request_id']) is not str or not re.fullmatch('[a-f0-9]{32}',req['request_id'])
            or type(req['case_id']) is not str or req['case_id'] not in fixed_inputs()
            or not exact_json_equal(req['source_hashes'],dict(HASHES))):
        raise ValueError('Rename request binding mismatch')
    validate_files(req['sources'])
    if not exact_json_equal({k:req[k] for k in ('commands','fixture_b64')},fixed_inputs()[req['case_id']]):
        raise ValueError('Rename fixed input changed')
    if (job['execution_authorized'] is not False or job['image']!=PINNED_IMAGE
            or job['profile_sha256']!=profile_hash() or type(job['program']) is not str
            or len(job['program'].encode())>100000 or job['program']!=_program(req)
            or job['program_sha256']!=hashlib.sha256(job['program'].encode()).hexdigest()):
        raise ValueError('Rename program/profile identity changed')
    return next(c for c in cases() if c['id']==req['case_id'])


def execute(*args,**kwargs):
    return {'status':'blocked','candidate_executed':False,'execution_authorized':False,
            'reason':'Offline exact binding; separate execution approval required'}


def _data(row):
    if type(row.get('exists')) is not bool:raise ValueError('Missing storage existence observation')
    if not row['exists']:
        if row.get('data_b64') is not None:raise ValueError('Absent storage has bytes')
        return None
    encoded=row.get('data_b64')
    if type(encoded) is not str or len(encoded)>22000:raise ValueError('Storage observation limit')
    data=base64.b64decode(encoded,validate=True)
    if len(data)>16384:raise ValueError('Storage byte limit')
    return data


def _grade_cli(frame,case):
    rows=frame['observations']
    if type(rows) is not list or len(rows)!=len(case['calls']):raise ValueError('Missing rename call observations')
    outcomes=[];captured=0;errors=[]
    for row,expected in zip(rows,case['calls']):
        if (type(row) is not dict or set(row)!={'return_code','stdout','stderr','error','exists','data_b64'}
                or row['return_code'] is not None and type(row['return_code']) is not int
                or any(type(row[k]) is not str or len(row[k].encode())>8192 for k in ('stdout','stderr'))
                or row['error'] is not None and (type(row['error']) is not str or not 1<=len(row['error'])<=80)):
            raise ValueError('Malformed rename CLI observation')
        captured+=len(row['stdout'].encode())+len(row['stderr'].encode())
        if captured>8192:raise ValueError('Shared CLI output limit')
        observed=_data(row)
        good=(row['error'] is None and row['return_code']==expected['expected_return_code']
              and row['stdout']==expected['expected_stdout'] and row['stderr']==expected['expected_stderr']
              and row['exists']==case['expected_storage_exists'])
        if case['require_unchanged_bytes']:
            initial=case['initial_storage_utf8'];storage_ok=observed==(None if initial is None else initial.encode())
        else:
            try:storage_ok=observed is not None and exact_json_equal(storage_profile._strict(observed.decode('utf-8')),case['expected_final_json'])
            except (ValueError,UnicodeError):storage_ok=False
        outcomes.append({'passed':bool(good and storage_ok),'storage_matches':storage_ok,'observation':row})
        if row['error'] is not None:errors.append(row['error'])
    inventory_ok=frame['entries']==(['tasks.json'] if case['expected_storage_exists'] else [])
    return {'passed':all(r['passed'] for r in outcomes) and inventory_ok,'calls':outcomes,
            'scratch_inventory_valid':inventory_ok,'runtime_errors':errors}


def _grade_fault(frame,case):
    row=frame['observation']
    if (type(row) is not dict or set(row)!={'returned','exception_type','exception_message','same_failure','save_calls','exists','data_b64'}
            or row['returned'] is not None and type(row['returned']) is not bool
            or type(row['same_failure']) is not bool or type(row['save_calls']) is not list
            or len(row['save_calls'])>3 or row['exception_type'] is not None and (type(row['exception_type']) is not str or len(row['exception_type'])>80)
            or row['exception_message'] is not None and (type(row['exception_message']) is not str or len(row['exception_message'])>1024)):
        raise ValueError('Malformed controlled fault observation')
    saved=copy.deepcopy(case['initial_json'])
    next(t for t in saved if t['id']==case['task_id'])['title']=case['new_title'].strip()
    for call in row['save_calls']:
        if type(call) is not dict or set(call)!={'target_matches','tasks'} or type(call['target_matches']) is not bool:
            raise ValueError('Malformed save attempt')
    save_ok=(len(row['save_calls'])==case['expected_save_calls']
        and all(c['target_matches'] and exact_json_equal(c['tasks'],saved) for c in row['save_calls']))
    observed=_data(row)
    initial=storage_profile._json(case['expected_persisted_json']).encode()+b'\n'
    checks={'save_attempt_valid':save_ok,'failure_propagated':row['returned'] is None and row['same_failure']
        and row['exception_type']==case['expected_exception_type'] and row['exception_message']==case['expected_exception_message'],
        'persisted_bytes_unchanged':observed==initial,'scratch_inventory_valid':frame['entries']==['tasks.json']}
    unexpected = (row['exception_type'] is not None and
        (row['exception_type']!=case['expected_exception_type'] or row['exception_message']!=case['expected_exception_message']))
    return {'passed':all(checks.values()),'checks':checks,'observation':row,
            'runtime_errors':[row['exception_type']] if unexpected else []}


def grade(job,raw,before,after):
    result={'status':'execution_error','passed':False,'failure_domain':'job_policy'}
    try:
        case=validate_job(job);result['failure_domain']='runtime_verification'
        cli_profile._transport_evidence(raw,before,after)
        result['failure_domain']='result_protocol'
        frame=storage_profile._strict(raw['stdout']);req=job['request']
        common={'version','profile','request_id','case_id','source_hashes','entries'}
        if (type(frame) is not dict or set(frame)!=common|({'observations'} if case['kind']=='cli' else {'observation'})
                or type(frame['version']) is not int or frame['version']!=1
                or any(not exact_json_equal(frame[k],req[k]) for k in ('profile','request_id','case_id','source_hashes'))
                or type(frame['entries']) is not list or any(type(x) is not str for x in frame['entries'])):
            raise ValueError('Rename frame identity/schema mismatch')
        observations=_grade_cli(frame,case) if case['kind']=='cli' else _grade_fault(frame,case)
        passed=observations['passed'];runtime=bool(observations['runtime_errors'])
        return {**observations,'status':'runtime_error' if runtime else 'passed' if passed else 'failed_assertion',
            'case_id':case['id'],'kind':case['kind'],'failure_domain':'runtime' if runtime else None if passed else 'functional_assertion',
            'functional_correctness':'observed_fixed_case_only','policy_decision':'accepted_exact_sources_fixed_inputs'}
    except (ValueError,TypeError,KeyError,UnicodeError,StopIteration,RecursionError) as exc:
        return {**result,'reason':type(exc).__name__+': '+str(exc)[:500]}
