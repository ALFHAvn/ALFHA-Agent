"""Offline binding for one reviewed coverage candidate and eight fixed cases."""

import ast
import hashlib
import inspect
import json
from pathlib import Path
import re
import uuid

from . import functional_harness as harness
from .docker_transport import PINNED_IMAGE
from .execution_backend import exact_json_equal
from .restock_observer import input_containers
from .task_manager_cli_profile import _transport_evidence

SOURCE_HASH = 'c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c'
ACCEPTANCE_HASH = 'ce362bd2272504753915d45d580adcfb6058cb3122f2baf50fcae509834a931a'
ACCEPTANCE = Path(__file__).resolve().parents[1] / 'pilots/coverage_summary/acceptance.json'
FILENAME = 'coverage_windows.py'
TASK_ID = 'exact_coverage_summary_v1'
CONTRACT = {'function': 'summarize_coverage', 'parameters': ['intervals']}
EXECUTION_ENABLED = False


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def vectors():
    raw = ACCEPTANCE.read_bytes()
    if _sha(raw) != ACCEPTANCE_HASH:
        raise ValueError('Coverage acceptance manifest changed')
    return json.loads(raw, object_pairs_hook=harness._unique)['tests']


def _request(source, request_id):
    if type(source) is not str or _sha(source.encode('utf-8')) != SOURCE_HASH:
        raise ValueError('Coverage candidate hash mismatch')
    if type(request_id) is not str or not re.fullmatch('[0-9a-f]{32}', request_id):
        raise ValueError('Invalid coverage request identity')
    checks = harness.policy.validate_source(source, CONTRACT)
    if not checks['static_policy_passed']:
        raise ValueError('Coverage candidate policy rejected: ' + '; '.join(checks['diagnostics']))
    return {'version': 1, 'request_id': request_id, 'task_id': TASK_ID,
            'function': CONTRACT['function'], 'parameters': CONTRACT['parameters'][:],
            'source': source, 'vectors': [{'args': row['args']} for row in vectors()]}


def _observe_coverage(value, retained):
    """Observe object identity before serialization; expected values stay on host."""
    fresh = False
    if type(value) is dict and set(value) == {'windows', 'total_duration'}:
        windows = value['windows']
        if (type(windows) is list and len(windows) <= 4096
                and all(type(window) is list and len(window) == 2 for window in windows)):
            output_ids = [id(item) for item in (value, windows, *windows)]
            fresh = (len(output_ids) == len(set(output_ids))
                     and set(output_ids).isdisjoint(id(item) for item in retained))
    return {'result': value, 'fresh': fresh}


def _worker_program(request):
    program = harness.worker_program(request)
    # The shared worker's set literals have randomized repr order. Freeze just
    # those bootstrap declarations so the exact job survives a new process.
    for name in ('PURE_CALLS', 'PURE_METHODS', 'STRING_METHODS', 'STRIP_FUNCTIONS',
                 'NORMALIZE_HASHES', 'ALLOWED_NODES'):
        pattern = r'^' + name + r'=(.+)$'
        matches = re.findall(pattern, program, re.MULTILINE)
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous policy bootstrap')
        value = ast.literal_eval(matches[0])
        if type(value) is set:
            program = re.sub(pattern, lambda _: name + '=set(' + repr(tuple(sorted(value))) + ')',
                             program, count=1, flags=re.MULTILINE)
    markers = {
        '\ndef worker_main(request_json):':
            '\n' + inspect.getsource(input_containers) + '\n' + inspect.getsource(_observe_coverage)
            + '\ndef worker_main(request_json):',
        "        args = json.loads(json.dumps(vector['args'], allow_nan=False))":
            "        args = json.loads(json.dumps(vector['args'], allow_nan=False))\n"
            "        retained = input_containers(args)",
        'value=_plain(value), args_after=_plain(args)':
            'value=_plain(_observe_coverage(value, retained)), args_after=_plain(args)',
    }
    for old, new in markers.items():
        if program.count(old) != 1:
            raise ValueError('Missing or ambiguous coverage observer boundary')
        program = program.replace(old, new, 1)
    if len(program.encode('utf-8')) > 100_000:
        raise ValueError('Coverage worker exceeds transport limit')
    return program


def profile_hash():
    digest = hashlib.sha256(harness.profile_hash().encode())
    for path in (Path(__file__), ACCEPTANCE, *(
        Path(__file__).with_name(name) for name in (
            'restock_observer.py', 'task_manager_cli_profile.py', 'task_manager_profile.py',
            'execution_backend.py', 'docker_transport.py', 'docker_readiness.py',
            'verify_docker_isolation.py', 'execution_image.json',
        )
    )):
        digest.update(path.name.encode() + path.read_bytes())
    return digest.hexdigest()


def _job(request):
    program = _worker_program(request)
    return {'request': request, 'program': program, 'image': PINNED_IMAGE,
            'source_sha256': SOURCE_HASH, 'acceptance_sha256': ACCEPTANCE_HASH,
            'profile_sha256': profile_hash(), 'program_sha256': _sha(program.encode('utf-8')),
            'execution_authorized': False}


def make_job(files):
    if type(files) is not dict or set(files) != {FILENAME}:
        raise ValueError('Only coverage_windows.py is in scope')
    return _job(_request(files[FILENAME], uuid.uuid4().hex))


def validate_job(job):
    if type(job) is not dict or type(job.get('request')) is not dict:
        raise ValueError('Incomplete coverage job')
    request = job['request']
    expected = _request(request.get('source'), request.get('request_id'))
    if not exact_json_equal(request, expected) or not exact_json_equal(job, _job(expected)):
        raise ValueError('Coverage job binding changed')


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False}


def grade(job, raw, before, after):
    """Grade only frames backed by verified transport and exact job identity."""
    domain = 'job_policy'
    try:
        validate_job(job)
        domain = 'runtime_verification'
        _transport_evidence(raw, before, after)
        domain = 'result_protocol'
        fixed = vectors()
        task = {'id': TASK_ID, 'tests': [
            {'args': row['args'], 'expected': {'result': row['expected'], 'fresh': True}}
            for row in fixed
        ]}
        result = harness.grade_execution(task, job['request'], raw)
        if result['status'] in ('passed', 'failed', 'runtime_error', 'result_error'):
            for observed in harness.parse_stream(job['request'], raw['stdout'])['rows']:
                row = result['results'][observed['index']]
                row['case_id'] = fixed[row['index']]['id']
                if observed['status'] != 'returned':
                    continue
                value = observed['value']
                if type(value) is not dict or set(value) != {'result', 'fresh'} or type(value['fresh']) is not bool:
                    raise ValueError('Missing or malformed trusted freshness observation')
                expected = fixed[row['index']]['expected']
                row.update(actual=value['result'], expected=expected, result_fresh=value['fresh'],
                           result_identity_valid=value['fresh'],
                           value_matches=exact_json_equal(value['result'], expected))
        result['failure_domain'] = {
            'passed': None, 'failed': 'functional_assertion',
            'runtime_error': 'runtime', 'result_error': 'runtime',
        }.get(result['status'], 'compilation' if result.get('failure_kind') == 'compilation_error' else domain)
        return result
    except (ValueError, TypeError, KeyError, RecursionError) as exc:
        return {'status': 'malformed_result' if domain == 'result_protocol' else 'execution_error',
                'passed': False, 'failure_domain': domain, 'reason': str(exc)[:500]}
