"""Offline exact-source binding for integrated time-window utilization."""

import ast
import hashlib
import inspect
import json
from pathlib import Path
import re
import uuid

from . import coverage_utilization_worker as worker
from . import functional_harness as harness
from .docker_transport import PINNED_IMAGE
from .execution_backend import exact_json_equal
from .restock_observer import input_containers
from .task_manager_cli_profile import _transport_evidence


TASK_ID = 'exact_coverage_utilization_v1'
EXECUTION_ENABLED = False
ACCEPTANCE = Path(__file__).resolve().parents[1] / 'pilots/coverage_utilization/acceptance.json'
ACCEPTANCE_HASH = 'b31cba2e209629a9cf742d25e46a6e26db71e06b2be72a270ee982f7df4580ef'
SOURCE_HASHES = {
    'window_clip.py': 'a169ead1a9a105550b36937ce7d0980e366a5656474b7ea4021a85fa59a999c4',
    'window_metrics.py': '548728cb3e6258c30f0ea418f1a252fb79205b73fbc62d77573821cd8064cbf0',
    'coverage_windows.py': 'c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c',
    'window_report.py': '178830e4dd54460c2e02695e08d8c2d12f0d61700812984d6d7046f09c6f28cd',
}
CONTRACTS = {
    'window_clip.py': {'function': 'clip_windows', 'parameters': ['intervals', 'start', 'end']},
    'window_metrics.py': {'function': 'summarize_usage', 'parameters': ['summary', 'start', 'end']},
    'coverage_windows.py': {'function': 'summarize_coverage', 'parameters': ['intervals']},
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def cases():
    raw = ACCEPTANCE.read_bytes()
    if _sha(raw) != ACCEPTANCE_HASH:
        raise ValueError('Utilization acceptance manifest changed')
    fixed = json.loads(raw, object_pairs_hook=harness._unique)['cases']
    # Supplemental diagnostic from the frozen correction review. It does not
    # change the original acceptance manifest or its eight-case denominator.
    covered = 2**54
    fixed.append({'id': 'precision_feedback_counterexample', 'args': [[[-2, covered]], 0, covered + 1],
                  'clipped': [[0, covered]], 'report': {'windows': [[0, covered]], 'metrics': {
                      'covered_ticks': covered, 'idle_ticks': 1, 'utilization_basis_points': 9999}},
                  'supplemental': True})
    return fixed


def _request(files, request_id):
    if type(files) is not dict or set(files) != set(SOURCE_HASHES):
        raise ValueError('Expected exactly the four reviewed utilization files')
    if type(request_id) is not str or not re.fullmatch('[0-9a-f]{32}', request_id):
        raise ValueError('Invalid utilization request identity')
    for filename, digest in SOURCE_HASHES.items():
        source = files[filename]
        if type(source) is not str or _sha(source.encode('utf-8')) != digest:
            raise ValueError(f'Utilization source hash mismatch for {filename}')
        if filename in CONTRACTS and not harness.policy.validate_source(source, CONTRACTS[filename])['static_policy_passed']:
            raise ValueError(f'Utilization policy rejected {filename}')
    worker._pipeline_body(files['window_report.py'])
    return {'version': 1, 'request_id': request_id, 'task_id': TASK_ID,
            'sources': {name: files[name] for name in SOURCE_HASHES},
            'vectors': [{'args': row['args']} for row in cases()]}


def _worker_program(request):
    # Reuse the existing restricted validator and result serializer. Replace
    # the single-function entry point with the exact-source composition driver.
    clip_input = {'task_id': TASK_ID, **CONTRACTS['window_clip.py'],
                  'source': request['sources']['window_clip.py']}
    base = harness.worker_program(clip_input)
    marker = '\ndef worker_main(request_json):'
    if base.count(marker) != 1:
        raise ValueError('Unexpected shared worker boundary')
    prefix = base.partition(marker)[0]
    for name in ('PURE_CALLS', 'PURE_METHODS', 'STRING_METHODS', 'STRIP_FUNCTIONS',
                 'NORMALIZE_HASHES', 'ALLOWED_NODES'):
        pattern = '^' + name + r'=(.+)$'
        values = re.findall(pattern, prefix, re.MULTILINE)
        if len(values) != 1:
            raise ValueError('Unexpected policy bootstrap layout')
        value = ast.literal_eval(values[0])
        if type(value) is set:
            line = name + '=set(' + repr(tuple(sorted(value))) + ')'
            prefix = re.sub(pattern, lambda _: line, prefix, count=1, flags=re.MULTILINE)
    program = ('\n'.join([prefix, 'UTILIZATION_HASHES=' + repr(SOURCE_HASHES),
                          'UTILIZATION_CONTRACTS=' + repr(CONTRACTS), inspect.getsource(input_containers),
                          Path(worker.__file__).read_text(encoding='utf-8')])
               + '\n_utilization_worker(' + repr(json.dumps(request, allow_nan=False)) + ')\n')
    if len(program.encode('utf-8')) > 100_000:
        raise ValueError('Utilization worker exceeds transport limit')
    return program


def profile_hash():
    digest = hashlib.sha256(harness.profile_hash().encode())
    for path in (Path(__file__), Path(worker.__file__), ACCEPTANCE, *(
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
            'source_hashes': SOURCE_HASHES.copy(), 'acceptance_sha256': ACCEPTANCE_HASH,
            'profile_sha256': profile_hash(), 'program_sha256': _sha(program.encode('utf-8')),
            'execution_authorized': False}


def make_job(files):
    return _job(_request(files, uuid.uuid4().hex))


def validate_job(job):
    if type(job) is not dict or type(job.get('request')) is not dict:
        raise ValueError('Incomplete utilization job')
    request = job['request']
    expected = _request(request.get('sources'), request.get('request_id'))
    if not exact_json_equal(request, expected) or not exact_json_equal(job, _job(expected)):
        raise ValueError('Utilization job binding changed')


def execute(*args, **kwargs):
    return {'status': 'blocked', 'candidate_executed': False, 'execution_authorized': False}


def expected_observation(case):
    summary = {'windows': case['report']['windows'],
               'total_duration': case['report']['metrics']['covered_ticks']}
    return {'clipped': case['clipped'], 'report': case['report'], 'clipped_fresh': True,
            'metrics_fresh': True, 'summary_before': summary, 'summary_after': summary}


def grade(job, raw, before, after):
    domain = 'job_policy'
    try:
        validate_job(job)
        domain = 'runtime_verification'
        _transport_evidence(raw, before, after)
        domain = 'result_protocol'
        fixed = cases()
        task = {'id': TASK_ID, 'tests': [
            {'args': case['args'], 'expected': expected_observation(case)} for case in fixed
        ]}
        result = harness.grade_execution(task, job['request'], raw)
        domains = {'passed': None, 'failed': 'functional_assertion',
                   'runtime_error': 'runtime', 'result_error': 'runtime'}
        result['failure_domain'] = domains.get(
            result['status'], 'compilation' if result.get('failure_kind') == 'compilation_error' else domain
        )
        for row, case in zip(result['results'], fixed):
            row.update(case_id=case['id'], supplemental=case.get('supplemental', False))
            if 'actual' not in row:
                continue
            value = row['actual']
            if (type(value) is not dict or value.keys() != row['expected'].keys()
                    or any(type(value[key]) is not bool for key in ('clipped_fresh', 'metrics_fresh'))):
                row.update(status='malformed_result', passed=False)
                result.update(status='malformed_result', passed=False, score=None, failure_domain=domain,
                              reason='Missing or malformed composition observations')
        original, diagnostic = result['results'][:-1], result['results'][-1]
        result['original_cases_passed'] = sum(row['passed'] for row in original)
        result['original_cases_planned'] = len(original)
        result['supplemental_passed'] = diagnostic['passed']
        result['passed_count'] = result['original_cases_passed'] + int(diagnostic['passed'])
        return result
    except (ValueError, TypeError, KeyError, RecursionError, SyntaxError) as error:
        return {'status': 'execution_error', 'passed': False, 'failure_domain': domain,
                'reason': str(error)[:500]}
