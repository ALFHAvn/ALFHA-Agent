"""Offline exact-candidate restock binding; no execution authorization or transport."""
import ast
import hashlib
import json
import inspect
from pathlib import Path
import uuid
from . import functional_harness as harness
from . import restock_observer as observer
from . import task_manager_cli_profile as transport_checks
from .docker_transport import PINNED_IMAGE
from .execution_backend import exact_json_equal

SOURCE_HASH = '1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112'
ACCEPTANCE_HASH = '5ca85af77773dce48d9d76170f7f419b2bfbc2494d971fee9abf835cfa26eff6'
ACCEPTANCE = Path(__file__).resolve().parents[1]/'pilots/restock/acceptance.json'
WORKER = harness.WORKER
TASK_ID = 'exact_restock_v1'
EXECUTION_ENABLED = False
DEPENDENCIES = {'restock_observer.py': '0cb91029ca0ccbac19652994fd0ee645137419c2073153cd636763e99a57c307', 'functional_harness.py': '7d8e8d07d6dd900f69fda1dcade4f543894aeecb081343b5a47705cf0026ca09', 'functional_worker.py': 'cc373e1798f44595be832b71abf9d76c672fea1c7ea64838c0b1f95b65ef9724', 'functional_validation.py': '7e09a2e11ec8d4acc178b4f7b59d5dd2b01b2b339c7ad064945343a73ea0f3fa', 'string_policy.py': '53b5d177ff73a1f5ffcf5029f1d7db91299a62c44e1049e8f44bd78715dd2ac1', 'task_manager_cli_profile.py': 'e3b17c52be026831487c5a1dcbd5455969c5934e77bd3d4d2684bbdfb2ed1ecf', 'execution_backend.py': 'd468ce1c8048d35285f482d700847db6deb58599d4b5469ba51e7051c3b9e8a4', 'docker_transport.py': '91ac0a8297fefaa4b4101c17a201e225b99e201c87ea1b78b45cabe85f2c6fe6', 'verify_docker_isolation.py': '16fe5eb0eed7af4ecf1ca111a4ad4ab76b90e8d2cb7529395d8fbfd6e6e2be48', 'execution_image.json': 'e29bfc539b2c57c433248a323aed4bc40576998817afc0bc95867e7dad0f725f'}


def vectors():
    for name, pin in DEPENDENCIES.items():
        if hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() != pin:
            raise ValueError('Reviewed dependency changed: '+name)
    data = ACCEPTANCE.read_bytes()
    if hashlib.sha256(data).hexdigest() != ACCEPTANCE_HASH:
        raise ValueError('Restock acceptance binding mismatch')
    return json.loads(data, object_pairs_hook=harness._unique)['tests']


def make_request(files):
    if type(files) is not dict or set(files) != {'restock.py'}:
        raise ValueError('Only exact restock.py is authorized')
    source = files['restock.py']
    if type(source) is not str or hashlib.sha256(source.encode()).hexdigest() != SOURCE_HASH:
        raise ValueError('Restock source binding mismatch')
    task = {'function': 'plan_restock', 'parameters': ['items']}
    checks = harness.policy.validate_source(source, task)
    if not checks['static_policy_passed']:
        raise ValueError('Restock policy rejected: '+ '; '.join(checks['diagnostics']))
    return {'version': 1, 'request_id': uuid.uuid4().hex, 'task_id': TASK_ID, **task,
            'source': source, 'vectors': [{'args': v['args']} for v in vectors()]}


def validate_request(request):
    if type(request) is not dict or set(request) != {
            'version','request_id','task_id','function','parameters','source','vectors'}:
        raise ValueError('Incomplete restock request')
    if (type(request['version']) is not int or request['version'] != 1
            or type(request['request_id']) is not str or len(request['request_id']) != 32
            or any(c not in '0123456789abcdef' for c in request['request_id'])
            or request['task_id'] != TASK_ID or request['function'] != 'plan_restock'
            or request['parameters'] != ['items']
            or type(request['source']) is not str
            or hashlib.sha256(request['source'].encode()).hexdigest() != SOURCE_HASH
            or not exact_json_equal(request['vectors'], [{'args':v['args']} for v in vectors()])):
        raise ValueError('Restock request binding mismatch')
    checks = harness.policy.validate_source(request['source'],
        {'function':request['function'], 'parameters':request['parameters']})
    if not checks['static_policy_passed']:
        raise ValueError('Restock policy rejected: '+ '; '.join(checks['diagnostics']))


def _observed_program(base):
    """Insert only at exact pinned worker boundaries; never alter candidate source."""
    markers = {
        '\ndef worker_main(request_json):':
            '\n'+inspect.getsource(observer.input_containers)+'\n'+
            inspect.getsource(observer.observe_restock)+'\ndef worker_main(request_json):',
        "        args = json.loads(json.dumps(vector['args'], allow_nan=False))":
            "        args = json.loads(json.dumps(vector['args'], allow_nan=False))\n"
            "        _restock_inputs = input_containers(args)",
        "value=_plain(value), args_after=_plain(args)":
            "value=_plain(observe_restock(value, _restock_inputs)), args_after=_plain(args)",
    }
    for old, new in markers.items():
        if base.count(old) != 1:
            raise ValueError('Restock observer boundary changed or ambiguous')
        base = base.replace(old, new, 1)
    return base


def worker_program(request):
    validate_request(request)
    base = harness.worker_program(request)
    base = _observed_program(base)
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
    program = '\n'.join(lines)+marker+base.split(marker)[1]
    if len(program.encode()) > 100000:
        raise ValueError('Restock program exceeds transport limit')
    return program


def profile_hash():
    digest = hashlib.sha256(harness.profile_hash().encode())
    for path in (Path(__file__), Path(observer.__file__), WORKER, ACCEPTANCE, Path(transport_checks.__file__),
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
        raise ValueError('Incomplete restock job')
    validate_request(job['request'])
    if (job['image'] != PINNED_IMAGE or job['source_sha256'] != SOURCE_HASH
            or job['acceptance_sha256'] != ACCEPTANCE_HASH or job['profile_sha256'] != profile_hash()
            or job['execution_authorized'] is not False or type(job['program']) is not str
            or job['program'] != worker_program(job['request'])
            or job['program_sha256'] != hashlib.sha256(job['program'].encode()).hexdigest()):
        raise ValueError('Restock job binding changed')


def execute(*args, **kwargs):
    return {'status':'blocked','candidate_executed':False,'execution_authorized':False,
            'reason':'Offline binding only; separate execution approval required'}


def grade(job, raw, before, after):
    """Validate exact job/runtime evidence, then grade untrusted frames on host."""
    result = {'status':'execution_error', 'passed':False, 'failure_domain':'job_policy'}
    try:
        validate_job(job)
        result['failure_domain'] = 'runtime_verification'
        transport_checks._transport_evidence(raw, before, after)
        fixed = vectors()
        task = {'id':TASK_ID, 'tests':[
            {'args':v['args'], 'expected':{'result':v['expected'], 'fresh':True}}
            for v in fixed]}
        result = harness.grade_execution(task, job['request'], raw)
        # The existing parser stays strict. Add the profile's envelope schema
        # without changing generic frame fields or overloading new_list.
        if result['status'] not in ('malformed_result', 'unexpected_output', 'execution_error',
                                    'output_limit', 'timeout'):
            observations = harness.parse_stream(job['request'], raw['stdout'])
            for row in observations['rows']:
                if row['status'] != 'returned':
                    continue
                value = row['value']
                if (type(value) is not dict or set(value) != {'result','fresh'}
                        or type(value['fresh']) is not bool):
                    result.update(status='malformed_result', passed=False,
                                  reason='Missing or malformed trusted freshness envelope')
                    result['results'][row['index']].update(status='malformed_result', passed=False)
                    continue
                outcome = result['results'][row['index']]
                expected = fixed[row['index']]['expected']
                outcome.update(actual=value['result'], expected=expected,
                               value_matches=exact_json_equal(value['result'], expected),
                               result_identity_valid=value['fresh'],
                               result_fresh=value['fresh'])
            if result['status'] == 'malformed_result':
                result['passed_count'] = sum(row['passed'] for row in result['results'])
                result['score'] = None  # Missing identity evidence is no valid final score.
        status = result['status']
        result['failure_domain'] = (None if result['passed'] else
            'result_protocol' if status in ('malformed_result','unexpected_output') else
            'runtime' if status in ('runtime_error','result_error') else
            'compilation' if result.get('failure_kind')=='compilation_error' else
            'functional_assertion' if status=='failed' else 'execution')
        return result
    except (ValueError, KeyError, TypeError, RecursionError) as exc:
        return {**result, 'reason':str(exc)[:500]}
