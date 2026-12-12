"""Offline exact-hash summary binding. No execution entry point or authorization."""
import hashlib
import ast
import json
from pathlib import Path
import uuid

from . import functional_harness as harness
from .execution_backend import exact_json_equal
from . import task_manager_cli_profile as cli_profile
from .docker_transport import PINNED_IMAGE

MODULE_HASH = '9ed112f641633bc9fdf9c9d0c29c5971f986772ceced6034ff7c593f605ab946'
FUNCTION_HASH = '083a898face480f93f2696e413338c85f664cd379cbef7bd8f80fbc873e06a1f'
ACCEPTANCE_HASH = '33846d66783741b91ec5537ffde6df8b3a3c66772d041f8bdbd5d75b4ebd542e'
ACCEPTANCE = Path(__file__).resolve().parents[1] / 'pilots/task_manager/summary_acceptance.json'
WORKER = Path(__file__).with_name('task_summary_worker.py')
TASK_ID = 'exact_task_summary_v1'
EXECUTION_ENABLED = False


def vectors():
    data = ACCEPTANCE.read_bytes()
    if hashlib.sha256(data).hexdigest() != ACCEPTANCE_HASH:
        raise ValueError('Summary acceptance binding mismatch')
    return json.loads(data)['vectors']


def make_request(files):
    if type(files) is not dict or set(files) != {'summary.py'}:
        raise ValueError('Only exact summary.py is authorized')
    module = files['summary.py']
    if type(module) is not str or hashlib.sha256(module.encode()).hexdigest() != MODULE_HASH:
        raise ValueError('Summary module binding mismatch')
    source = '\n'.join(module.split('\n')[5:15])
    if hashlib.sha256(source.encode()).hexdigest() != FUNCTION_HASH:
        raise ValueError('Summary function binding mismatch')
    task = {'function': 'summarize_tasks', 'parameters': ['tasks']}
    checks = harness.policy.validate_source(source, task)
    if not checks['static_policy_passed']:
        raise ValueError('Summary policy rejected: ' + '; '.join(checks['diagnostics']))
    return {'version': 1, 'request_id': uuid.uuid4().hex, 'task_id': TASK_ID,
            **task, 'source': source, 'vectors': [{'args': [v['tasks']]} for v in vectors()]}


def validate_request(request):
    if type(request) is not dict or set(request) != {
            'version', 'request_id', 'task_id', 'function', 'parameters', 'source', 'vectors'}:
        raise ValueError('Incomplete summary request')
    if (type(request['version']) is not int or request['version'] != 1
            or type(request['request_id']) is not str or len(request['request_id']) != 32
            or any(c not in '0123456789abcdef' for c in request['request_id'])
            or request['task_id'] != TASK_ID or request['function'] != 'summarize_tasks'
            or request['parameters'] != ['tasks'] or type(request['source']) is not str
            or hashlib.sha256(request['source'].encode()).hexdigest() != FUNCTION_HASH
            or not exact_json_equal(request['vectors'], [{'args': [v['tasks']]} for v in vectors()])):
        raise ValueError('Summary request binding mismatch')


def worker_program(request):
    validate_request(request)
    # Reuse the existing trusted policy/bootstrap, removing only its final invocation.
    base = harness.worker_program(request)
    marker = '\nworker_main('
    if base.count(marker) != 1:
        raise ValueError('Worker bootstrap boundary changed')
    bootstrap = base.split(marker)[0]
    # Generic bootstrap uses repr(set), whose order changes across Python processes.
    # Canonicalize only trusted allowlist assignments; candidate strings stay exact.
    names = {'PURE_CALLS', 'PURE_METHODS', 'STRING_METHODS', 'STRIP_FUNCTIONS',
             'NORMALIZE_HASHES', 'ALLOWED_NODES'}
    lines = bootstrap.split('\n')
    seen = set()
    for index, line in enumerate(lines):
        name, separator, literal = line.partition('=')
        if separator and name in names:
            if name in seen:
                raise ValueError('Ambiguous policy bootstrap assignment')
            seen.add(name)
            value = ast.literal_eval(literal)
            if type(value) is set:
                if any(type(item) is not str for item in value):
                    raise ValueError('Unsupported policy set')
                lines[index] = name + '=set(' + repr(tuple(sorted(value))) + ')'
    if seen != names:
        raise ValueError('Incomplete policy bootstrap')
    program = ('\n'.join(lines) + '\nSUMMARY_FUNCTION_HASH=' + repr(FUNCTION_HASH) + '\n'
            + WORKER.read_text(encoding='utf-8') + '\nsummary_main(' + repr(request) + ')\n')
    if len(program.encode()) > 100000:
        raise ValueError('Summary program exceeds transport input limit')
    return program


def profile_hash():
    digest = hashlib.sha256(harness.profile_hash().encode())
    for path in (Path(__file__), WORKER, ACCEPTANCE, Path(cli_profile.__file__),
                 *[Path(__file__).with_name(name) for name in (
                     'task_manager_profile.py', 'execution_backend.py', 'docker_transport.py',
                     'verify_docker_isolation.py', 'execution_image.json')]):
        digest.update(path.name.encode() + path.read_bytes())
    return digest.hexdigest()


def make_job(files):
    request = make_request(files)
    program = worker_program(request)
    return {'request': request, 'program': program, 'image': PINNED_IMAGE,
            'module_sha256': MODULE_HASH, 'function_sha256': FUNCTION_HASH,
            'acceptance_sha256': ACCEPTANCE_HASH, 'profile_sha256': profile_hash(),
            'program_sha256': hashlib.sha256(program.encode()).hexdigest(),
            'execution_authorized': False}


def validate_job(job):
    fields = {'request', 'program', 'image', 'module_sha256', 'function_sha256',
              'acceptance_sha256', 'profile_sha256', 'program_sha256', 'execution_authorized'}
    if type(job) is not dict or set(job) != fields:
        raise ValueError('Incomplete summary job')
    validate_request(job['request'])
    if (job['image'] != PINNED_IMAGE or job['module_sha256'] != MODULE_HASH
            or job['function_sha256'] != FUNCTION_HASH or job['acceptance_sha256'] != ACCEPTANCE_HASH
            or job['profile_sha256'] != profile_hash() or job['execution_authorized'] is not False
            or type(job['program']) is not str or job['program'] != worker_program(job['request'])
            or job['program_sha256'] != hashlib.sha256(job['program'].encode()).hexdigest()):
        raise ValueError('Summary job binding changed')


def grade(job, raw, before, after):
    """Require existing strict runtime/isolation evidence before interpreting results."""
    result = {'status': 'execution_error', 'passed': False, 'failure_domain': 'job_policy'}
    try:
        validate_job(job)
        result['failure_domain'] = 'runtime_verification'
        cli_profile._transport_evidence(raw, before, after)
        result = _grade_observations(job['request'], raw)
        result['failure_domain'] = (None if result['passed'] else
                                   'result_protocol' if result['status'] in ('malformed_result', 'unexpected_output')
                                   else 'runtime' if result['status'] in ('runtime_error', 'execution_error', 'timeout')
                                   else 'functional_assertion')
        return result
    except (ValueError, KeyError, TypeError) as exc:
        return {**result, 'reason': str(exc)}


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False,
            'reason': 'Offline binding only; separate candidate execution approval required'}


def _grade_observations(request, raw):
    """Strictly decode paired observations; existing grader handles transport/errors."""
    validate_request(request)
    task = {'id': TASK_ID, 'tests': [{'args': [v['tasks']], 'expected': v['expected']} for v in vectors()]}
    rejected = {'status': 'malformed_result', 'passed': False, 'passed_count': 0,
                'planned': 8, 'executed': 0, 'reason': 'Missing or invalid paired observations'}
    try:
        text = raw['stdout']
        if type(text) is not str or len(text.encode()) > 65536 or not text.endswith('\n'):
            return rejected
        frames = [json.loads(line, object_pairs_hook=harness._unique,
                            parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Nonfinite')))
                  for line in text.splitlines()]
        converted = [[], []]
        identities = {}
        for frame in frames:
            if type(frame) is not dict:
                return rejected
            if frame.get('kind') != 'vector_result':
                for target in converted:
                    target.append(frame)
                continue
            if (set(frame) != {'kind', 'index', 'status', 'calls', 'new_dict', 'error'}
                    or type(frame['new_dict']) is not bool or type(frame['calls']) is not list
                    or type(frame['index']) is not int):
                return rejected
            returned = frame['status'] == 'returned'
            if (returned and (len(frame['calls']) != 2 or frame['error'] is not None)
                    or not returned and (frame['status'] != 'runtime_error' or len(frame['calls']) > 1
                                         or frame['new_dict'] is not False)):
                return rejected
            identities[frame['index']] = frame['new_dict']
            for call in frame['calls']:
                if type(call) is not dict or set(call) != {'value', 'args_after'}:
                    return rejected
                harness._plain(call)
            for i, target in enumerate(converted):
                call = frame['calls'][i] if returned else {'value': None, 'args_after': None}
                target.append({'kind': 'vector_result', 'index': frame['index'], 'status': frame['status'],
                               **call, 'new_list': False, 'error': frame['error']})
        grades = [harness.grade_execution(task, request, {**raw, 'stdout': ''.join(
            json.dumps(f) + '\n' for f in frameset)}) for frameset in converted]
        result = grades[0]
        for index, outcome in enumerate(result['results']):
            second = grades[1]['results'][index]
            identity = identities.get(index) is True
            outcome['second_call'] = second
            outcome['fresh_dictionary'] = identity
            outcome['passed'] = outcome['passed'] and second['passed'] and identity
            if outcome['status'] == 'passed' and not outcome['passed']:
                outcome['status'] = 'failed_assertion'
        result['passed_count'] = sum(row['passed'] for row in result['results'])
        result['passed'] = all(g['passed'] for g in grades) and result['passed_count'] == 8
        result['score'] = result['passed_count'] / 8 if result['executed'] else None
        if result['status'] in ('passed', 'failed'):
            result['status'] = 'passed' if result['passed'] else 'failed'
        return result
    except (KeyError, TypeError, ValueError, RecursionError):
        return rejected
