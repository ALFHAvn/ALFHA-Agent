"""Exact encoder function and six fixed vectors; job data/grading, execute blocked."""
import ast
import copy
import hashlib
import inspect
import json
from pathlib import Path
import re
import uuid

from . import functional_harness as harness
from . import functional_validation as policy
from . import normalize_profile
from . import task_manager_profile as storage_profile
from .task_manager_cli_profile import _transport_evidence
from .execution_backend import exact_json_equal
from .docker_transport import PINNED_IMAGE

PROFILE = 'reviewed-coder-encode-runs-v1'
MODULE_SHA256 = 'e430f1044f25717693cce26eb361200ff7f7a998c6cd642927013654d0de52d8'
FUNCTION_SHA256 = '96e79631bd376ce61f41dc00a62ddb28a8f6ad9fc8f889ff2f556d142e85d19e'
CASE_FILE = Path(__file__).with_name('coding_context_acceptance.json')
CASE_SHA256 = '7eb628c77d24a0f30b6ea954e7ce524050ceae670856539d065aedfc3991497c'
WORKER = Path(__file__).with_name('runs_freshness_worker.py')


def identity_observations(first, second, original):
    """Pure object checks; never accepts source or invokes candidate functions."""
    lists = type(first) is list and type(second) is list
    pairs = lists and all(type(pair) is list and len(pair) == 2 for pair in first + second)
    return {
        'types_ok': pairs and all(type(pair[0]) is int and type(pair[1]) is int
                                 and pair[1] > 0 for pair in first + second),
        'outer_fresh': lists and first is not original and second is not original and first is not second,
        'pairs_unique': pairs and all(result[i] is not result[j] for result in (first, second)
                                     for i in range(len(result)) for j in range(i)),
        'pairs_disjoint': pairs and all(left is not right for left in first for right in second),
    }


def cases():
    if hashlib.sha256(CASE_FILE.read_bytes()).hexdigest() != CASE_SHA256:
        raise ValueError('Encoder acceptance changed')
    task = json.loads(CASE_FILE.read_bytes())['encode_runs']
    if task['function'] != 'encode_runs' or task['parameters'] != ['values'] or len(task['vectors']) != 6:
        raise ValueError('Encoder contract changed')
    return copy.deepcopy(task['vectors'])


def validate_files(files):
    if type(files) is not dict or set(files) != {'runs.py'} or type(files['runs.py']) is not str:
        raise ValueError('Require only exact reviewed runs.py')
    source = files['runs.py']
    if len(source.encode()) > 100000 or hashlib.sha256(source.encode()).hexdigest() != MODULE_SHA256:
        raise ValueError('Reviewed module bytes mismatch')
    tree = ast.parse(source)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    if len(functions) != 1:
        raise ValueError('Exact encoder function required')
    function = ast.get_source_segment(source, functions[0])
    if hashlib.sha256(function.encode()).hexdigest() != FUNCTION_SHA256:
        raise ValueError('Exact function slice changed')
    checks = policy.validate_source(function, {'function': 'encode_runs', 'parameters': ['values']})
    if not checks['static_policy_passed']:
        raise ValueError('Existing pure-function policy rejected candidate')
    return function


def _plain_source():
    tree = ast.parse(harness.WORKER.read_text(encoding='utf-8'))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == '_plain']
    if len(functions) != 1:
        raise ValueError('Existing bounded serializer unavailable')
    return ast.get_source_segment(harness.WORKER.read_text(encoding='utf-8'), functions[0])


def profile_hash():
    digest = hashlib.sha256()
    for path in (Path(__file__), WORKER, CASE_FILE, harness.WORKER,
                 *[Path(__file__).with_name(name) for name in ('functional_validation.py', 'string_policy.py',
                    'normalize_profile.py', 'functional_harness.py', 'task_manager_profile.py', 'task_manager_cli_profile.py',
                    'execution_backend.py', 'docker_transport.py', 'verify_docker_isolation.py', 'execution_image.json')]):
        digest.update(path.name.encode()+path.read_bytes())
    digest.update(PINNED_IMAGE.encode())
    return digest.hexdigest()


def _program(request):
    # Stable ordered literals make frozen programs reproducible across processes.
    prefix = 'import ast\nimport hashlib\nMAX_SOURCE_BYTES=100000\nMAX_AST_NODES=5000\n'
    for name, value in (('PURE_CALLS', policy.PURE_CALLS), ('PURE_METHODS', policy.PURE_METHODS),
                        ('STRING_METHODS', policy.STRING_METHODS), ('STRIP_FUNCTIONS', policy.STRIP_FUNCTIONS),
                        ('ALLOWED_NODES', policy.ALLOWED_NODES), ('NORMALIZE_HASHES', normalize_profile.SOURCE_HASHES)):
        prefix += name+'=set('+repr(sorted(value))+')\n'
    for name, value in (('NORMALIZE_SCOPE', normalize_profile.SCOPE), ('RUNS_PROFILE', PROFILE),
                        ('MODULE_SHA256', MODULE_SHA256), ('FUNCTION_SHA256', FUNCTION_SHA256),
                        ('FIXED_INPUTS', [{'args': row['args']} for row in cases()])):
        prefix += name+'='+repr(value)+'\n'
    prefix += '\n'.join(inspect.getsource(fn) for fn in
        (policy.string_diagnostics, policy.scoped_normalize_allowed, policy.validate_source))+'\n'
    return prefix+_plain_source()+'\n'+inspect.getsource(identity_observations)+'\n'+WORKER.read_text(encoding='utf-8')+'\nruns_worker('+repr(json.dumps(request, allow_nan=False)) + ')\n'


def build_job(files):
    source = validate_files(files)
    request = {'version': 1, 'profile': PROFILE, 'request_id': uuid.uuid4().hex, 'module_sha256': MODULE_SHA256,
               'source_sha256': FUNCTION_SHA256, 'source': source, 'vectors': [{'args': row['args']} for row in cases()]}
    program = _program(request)
    if len(program.encode()) > 100000:
        raise ValueError('Program exceeds transport input limit')
    return {'request': request, 'module_source': files['runs.py'], 'program': program,
            'program_sha256': hashlib.sha256(program.encode()).hexdigest(),
            'profile_sha256': profile_hash(), 'image': PINNED_IMAGE, 'execution_authorized': False}


def validate_job(job):
    if type(job) is not dict or set(job) != {'request', 'module_source', 'program', 'program_sha256', 'profile_sha256', 'image', 'execution_authorized'}:
        raise ValueError('Invalid encoder job schema')
    function = validate_files({'runs.py': job['module_source']})
    request = job['request']
    if (type(request) is not dict or set(request) != {'version', 'profile', 'request_id', 'module_sha256', 'source_sha256', 'source', 'vectors'}
            or type(request['version']) is not int or request['version'] != 1 or request['profile'] != PROFILE
            or type(request['request_id']) is not str or not re.fullmatch('[0-9a-f]{32}', request['request_id'])
            or request['module_sha256'] != MODULE_SHA256 or request['source_sha256'] != FUNCTION_SHA256
            or request['source'] != function
            or not exact_json_equal(request['vectors'], [{'args': row['args']} for row in cases()])):
        raise ValueError('Exact function/request/inputs changed')
    if (job['profile_sha256'] != profile_hash() or job['image'] != PINNED_IMAGE or job['execution_authorized'] is not False
            or type(job['program']) is not str or len(job['program'].encode()) > 100000
            or job['program'] != _program(request) or hashlib.sha256(job['program'].encode()).hexdigest() != job['program_sha256']):
        raise ValueError('Encoder program/profile changed')
    return cases()


def grade(job, raw, before, after):
    result = {'status': 'execution_error', 'passed': False, 'failure_domain': 'job_policy',
              'functional_correctness': 'not_established', 'vectors_observed': 0, 'passed_vectors': 0, 'calls_observed': 0,
              'results': [{'index': i, 'status': 'not_run'} for i in range(6)]}
    try:
        vectors = validate_job(job)
        result['failure_domain'] = 'runtime_verification'
        _transport_evidence(raw, before, after)
        result['failure_domain'] = 'result_protocol'
        frame = storage_profile._strict(raw['stdout'])
        request = job['request']
        if (type(frame) is not dict or set(frame) != {'version', 'profile', 'request_id', 'module_sha256', 'source_sha256', 'rows'}
                or type(frame['version']) is not int or frame['version'] != 1
                or any(frame[key] != request[key] for key in ('profile', 'request_id', 'module_sha256', 'source_sha256'))
                or type(frame['rows']) is not list or len(frame['rows']) != 6):
            raise ValueError('Incomplete encoder frame identity/schema')
        results = []
        flags = ('types_ok', 'outer_fresh', 'pairs_unique', 'pairs_disjoint')
        values = ('first_before', 'first_after', 'second', 'args_after_first', 'args_after_second')
        fields = {'index', 'status', 'calls_attempted', 'error', *flags, *values}
        for index, (row, vector) in enumerate(zip(frame['rows'], vectors)):
            if (type(row) is not dict or set(row) != fields or type(row['index']) is not int or row['index'] != index
                    or row['status'] not in ('returned', 'runtime_error')
                    or type(row['calls_attempted']) is not int or not 0 <= row['calls_attempted'] <= 2
                    or any(type(row[key]) is not bool for key in flags)):
                raise ValueError('Malformed encoder observation')
            for key in values:
                harness._plain(row[key])
            if row['status'] == 'returned':
                if row['error'] is not None or row['calls_attempted'] != 2:
                    raise ValueError('Incomplete returned observation')
                assertions = {key: exact_json_equal(row[key], vector['expected']) for key in ('first_before', 'first_after', 'second')}
                assertions.update({key: exact_json_equal(row[key], vector['args']) for key in ('args_after_first', 'args_after_second')})
                # Independently check value types; identity observations require trusted container execution.
                shape = all(type(row[key]) is list and all(type(pair) is list and len(pair) == 2
                    and type(pair[0]) is int and type(pair[1]) is int and pair[1] > 0 for pair in row[key])
                    for key in ('first_before', 'first_after', 'second'))
                assertions.update({key: row[key] for key in flags})
                assertions['host_shape'] = shape
                good = all(assertions.values())
                results.append({'index': index, 'status': 'passed' if good else 'failed_assertion',
                                'passed': good, 'calls_observed': 2, 'assertions': assertions})
            else:
                if type(row['error']) is not str or not 1 <= len(row['error']) <= 512:
                    raise ValueError('Invalid runtime error observation')
                results.append({'index': index, 'status': 'runtime_error', 'passed': False,
                                'calls_observed': row['calls_attempted'], 'error': row['error']})
        passed = sum(row['passed'] for row in results)
        runtime = any(row['status'] == 'runtime_error' for row in results)
        result.update(status='runtime_error' if runtime else 'passed' if passed == 6 else 'failed_assertion',
                      passed=passed == 6, passed_vectors=passed, vectors_observed=6,
                      calls_observed=sum(row['calls_observed'] for row in results), results=results,
                      functional_correctness='observed_six_fixed_vectors_and_freshness_only',
                      failure_domain='candidate_runtime' if runtime else None if passed == 6 else 'functional_assertion')
    except Exception as exc:
        result['reason'] = type(exc).__name__+': '+str(exc)[:500]
    return result


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False,
            'reason': 'Separate explicit execution approval and one-use runner required'}
