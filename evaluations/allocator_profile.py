"""Offline exact-candidate allocator binding; no execution authorization or transport."""
import ast
import hashlib
import json
from pathlib import Path
import uuid
from . import functional_harness as harness
from . import task_manager_cli_profile as transport_checks
from .docker_transport import PINNED_IMAGE
from .execution_backend import exact_json_equal

SOURCE_HASH = 'a5c2912d280fd9c6a2b8a76dc24d4c6ba3d30fb606bcfd8337d81cf5da801385'
ACCEPTANCE_HASH = 'eec00b7f8a06a9ed1ae4415c6959b127f28df879a4111cd857751bb3a7c93728'
ACCEPTANCE = Path(__file__).resolve().parents[1]/'pilots/capacity_allocator/acceptance.json'
WORKER = Path(__file__).with_name('allocator_worker.py')
TASK_ID = 'exact_capacity_allocator_v1'
EXECUTION_ENABLED = False


def vectors():
    data = ACCEPTANCE.read_bytes()
    if hashlib.sha256(data).hexdigest() != ACCEPTANCE_HASH:
        raise ValueError('Allocator acceptance binding mismatch')
    return json.loads(data)['tests']


def make_request(files):
    if type(files) is not dict or set(files) != {'allocator.py'}:
        raise ValueError('Only exact allocator.py is authorized')
    source = files['allocator.py']
    if type(source) is not str or hashlib.sha256(source.encode()).hexdigest() != SOURCE_HASH:
        raise ValueError('Allocator source binding mismatch')
    task = {'function': 'allocate_capacity', 'parameters': ['capacities', 'demand']}
    checks = harness.policy.validate_source(source, task)
    if not checks['static_policy_passed']:
        raise ValueError('Allocator policy rejected: '+ '; '.join(checks['diagnostics']))
    return {'version': 1, 'request_id': uuid.uuid4().hex, 'task_id': TASK_ID, **task,
            'source': source, 'vectors': [{'args': v['args']} for v in vectors()]}


def validate_request(request):
    if type(request) is not dict or set(request) != {
            'version','request_id','task_id','function','parameters','source','vectors'}:
        raise ValueError('Incomplete allocator request')
    if (type(request['version']) is not int or request['version'] != 1
            or type(request['request_id']) is not str or len(request['request_id']) != 32
            or any(c not in '0123456789abcdef' for c in request['request_id'])
            or request['task_id'] != TASK_ID or request['function'] != 'allocate_capacity'
            or request['parameters'] != ['capacities','demand']
            or type(request['source']) is not str
            or hashlib.sha256(request['source'].encode()).hexdigest() != SOURCE_HASH
            or not exact_json_equal(request['vectors'], [{'args':v['args']} for v in vectors()])):
        raise ValueError('Allocator request binding mismatch')
    checks = harness.policy.validate_source(request['source'],
        {'function':request['function'], 'parameters':request['parameters']})
    if not checks['static_policy_passed']:
        raise ValueError('Allocator policy rejected: '+ '; '.join(checks['diagnostics']))


def worker_program(request):
    validate_request(request)
    base = harness.worker_program(request)
    marker = '\nworker_main('
    if base.count(marker) != 1:
        raise ValueError('Worker bootstrap boundary changed')
    lines = base.split(marker)[0].split('\n')
    names = {'PURE_CALLS','PURE_METHODS','STRING_METHODS','STRIP_FUNCTIONS',
             'NORMALIZE_HASHES','ALLOWED_NODES'}
    seen = set()
    for i, line in enumerate(lines):
        name, sep, literal = line.partition('=')
        if sep and name in names:
            if name in seen:
                raise ValueError('Ambiguous policy bootstrap')
            seen.add(name); value = ast.literal_eval(literal)
            if type(value) is set:
                if any(type(v) is not str for v in value):
                    raise ValueError('Unsupported policy set')
                lines[i] = name+'=set('+repr(tuple(sorted(value)))+')'
    if seen != names:
        raise ValueError('Incomplete policy bootstrap')
    args_json = json.dumps(request['vectors'], sort_keys=True, separators=(',',':'))
    program = ('\n'.join(lines)+'\nALLOCATOR_SOURCE_HASH='+repr(SOURCE_HASH)
        +'\nALLOCATOR_ARGS_HASH='+repr(hashlib.sha256(args_json.encode()).hexdigest())+'\n'
        +WORKER.read_text(encoding='utf-8')+'\nallocator_main('+repr(request)+')\n')
    if len(program.encode()) > 100000:
        raise ValueError('Allocator program exceeds transport limit')
    return program


def profile_hash():
    digest = hashlib.sha256(harness.profile_hash().encode())
    for path in (Path(__file__), WORKER, ACCEPTANCE, Path(transport_checks.__file__),
                 *[Path(__file__).with_name(n) for n in ('task_manager_profile.py',
                   'execution_backend.py','docker_transport.py','verify_docker_isolation.py','execution_image.json')]):
        digest.update(path.name.encode()+path.read_bytes())
    return digest.hexdigest()


def make_job(files):
    request = make_request(files); program = worker_program(request)
    return {'request':request, 'program':program, 'image':PINNED_IMAGE,
            'source_sha256':SOURCE_HASH, 'acceptance_sha256':ACCEPTANCE_HASH,
            'profile_sha256':profile_hash(), 'program_sha256':hashlib.sha256(program.encode()).hexdigest(),
            'execution_authorized':False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request','program','image','source_sha256',
            'acceptance_sha256','profile_sha256','program_sha256','execution_authorized'}:
        raise ValueError('Incomplete allocator job')
    validate_request(job['request'])
    if (job['image'] != PINNED_IMAGE or job['source_sha256'] != SOURCE_HASH
            or job['acceptance_sha256'] != ACCEPTANCE_HASH or job['profile_sha256'] != profile_hash()
            or job['execution_authorized'] is not False or type(job['program']) is not str
            or job['program'] != worker_program(job['request'])
            or job['program_sha256'] != hashlib.sha256(job['program'].encode()).hexdigest()):
        raise ValueError('Allocator job binding changed')


def execute(*args, **kwargs):
    return {'status':'blocked','candidate_executed':False,'execution_authorized':False,
            'reason':'Offline binding only; separate execution approval required'}


def grade(job, raw, before, after):
    result = {'status':'execution_error','passed':False,'failure_domain':'job_policy'}
    try:
        validate_job(job)
        result['failure_domain'] = 'runtime_verification'
        transport_checks._transport_evidence(raw,before,after)
        result = _grade_observations(job['request'],raw)
        result['failure_domain'] = (None if result['passed'] else
            'result_protocol' if result['status']=='malformed_result' else
            'runtime' if result['status']=='runtime_error' else 'functional_assertion')
        return result
    except (ValueError,KeyError,TypeError,RecursionError) as exc:
        return {**result,'reason':str(exc)}


def _grade_observations(request, raw):
    """Grade paired observations only; no candidate invocation or transport."""
    validate_request(request)
    expected = vectors()
    rejected = {'status':'malformed_result','passed':False,'planned':len(expected),
                'executed':0,'calls_completed':0,'passed_count':0,'score':None,'results':[],
                'reason':'Invalid paired allocator observations'}
    try:
        text = raw['stdout']
        if type(text) is not str or len(text.encode()) > 65536 or not text.endswith('\n'):
            return rejected
        frames = [json.loads(line, object_pairs_hook=harness._unique,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Nonfinite')))
            for line in text.splitlines()]
        if any(type(f) is not dict for f in frames) or len(frames)<2:
            return rejected
        header = {'kind':'start','version':1,'request_id':request['request_id'],'task_id':TASK_ID}
        if not exact_json_equal(frames[0],header):
            return rejected
        rows = frames[1:-1]
        if len(rows)%2 or len(rows)>2*len(expected):
            return rejected
        count = len(rows)//2
        if not exact_json_equal(frames[-1],{'kind':'end','count':count}):
            return rejected
        results=[]; runtime=False; calls_completed=0
        for index in range(count):
            start,row = rows[2*index:2*index+2]
            if (not exact_json_equal(start,{'kind':'vector_start','index':index})
                    or set(row) != {'kind','index','status','calls','new_dict','new_allocations','error'}
                    or row['kind']!='vector_result' or type(row['index']) is not int or row['index']!=index
                    or type(row['calls']) is not list or type(row['new_dict']) is not bool
                    or type(row['new_allocations']) is not bool):
                return rejected
            returned = row['status']=='returned'
            if returned:
                if len(row['calls'])!=2 or row['error'] is not None:
                    return rejected
            elif (row['status']!='runtime_error' or len(row['calls'])>1
                  or row['new_dict'] or row['new_allocations'] or type(row['error']) is not str
                  or not 1<=len(row['error'])<=1024 or index!=count-1):
                return rejected
            checks=[]
            for call in row['calls']:
                if type(call) is not dict or set(call)!={'value','args_after'}:
                    return rejected
                harness._plain(call)
                one_request={**request,'vectors':[request['vectors'][index]]}
                one_task={'id':TASK_ID,'tests':[expected[index]]}
                stream=[{'kind':'start','version':1,'request_id':request['request_id'],'task_id':TASK_ID},
                    {'kind':'vector_start','index':0},
                    {'kind':'vector_result','index':0,'status':'returned',**call,'new_list':False,'error':None},
                    {'kind':'end','count':1}]
                call_grade=harness.grade_execution(one_task,one_request,{**raw,'stdout':''.join(json.dumps(f)+'\n' for f in stream)})
                if call_grade['status'] in ('malformed_result','unexpected_output','execution_error','timeout','output_limit'):
                    return rejected
                checks.append(call_grade['results'][0])
            calls_completed+=len(checks)
            passed=returned and all(c['passed'] for c in checks) and row['new_dict'] and row['new_allocations']
            results.append({'index':index,'id':expected[index]['id'],'passed':passed,
                'status':'passed' if passed else 'failed_assertion' if returned else 'runtime_error',
                'calls':checks,'fresh_dictionary':row['new_dict'],'fresh_allocations':row['new_allocations'],
                'error':row['error']})
            runtime=not returned
        if count!=len(expected) and not runtime:
            return rejected
        passed_count=sum(r['passed'] for r in results)
        return {'status':'runtime_error' if runtime else 'passed' if passed_count==len(expected) else 'failed',
            'passed':passed_count==len(expected),'planned':len(expected),'executed':count,
            'calls_completed':calls_completed,'passed_count':passed_count,'score':None if runtime else passed_count/len(expected),
            'unexecuted':len(expected)-count,'results':results}
    except (ValueError,KeyError,TypeError,RecursionError):
        return rejected
