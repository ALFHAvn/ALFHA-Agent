"""Separate structural evidence, selected test contracts and human acceptance.

No model calls, candidate execution, original-source access or approval permits.
"""
import hashlib

from evaluations.contract_diagnostics import test_contract
from git_checkpoints import SafetyError, _path, MAX_FILE_BYTES


def assessment(report, expected_tests=None):
    """Expected tests come only from an explicit caller, never embedded report data."""
    validation = report.get('validation')
    known_good = (report.get('ready_for_human_review') is True and
        isinstance(validation, dict) and validation.get('passed') is True and
        report.get('source_unchanged') is True and report.get('workspace_discarded') is True and
        report.get('errors') == [] and report.get('rejected_changes') == [] and
        report.get('missing_required_changes') == [])
    structural = 'ready_for_review' if known_good else (
        'not_ready' if report.get('ready_for_human_review') is False else 'unverified')
    contracts = []
    if expected_tests is not None:
        if not isinstance(expected_tests, dict) or not expected_tests:
            raise ValueError('Provide a nonempty explicit filename-to-expected-test-source map')
        files = report.get('final_files')
        request = report.get('request')
        hashes = report.get('candidate_hashes')
        authorization = request.get('authorized_files') if isinstance(request, dict) else None
        if any(not isinstance(value, dict) for value in (files, authorization, hashes)):
            raise ValueError('Missing candidate snapshot, authorization or hashes')
        for name, expected in expected_tests.items():
            try:
                _path(name)
            except (SafetyError, TypeError) as exc:
                raise ValueError('Invalid contract filename') from exc
            operations = authorization.get(name)
            if not isinstance(operations, list) or any(not isinstance(op, str) for op in operations) or not {'read', 'modify'} <= set(operations):
                raise ValueError('Contract requires an explicitly authorized mutable file: ' + name)
            actual = files.get(name)
            if not isinstance(expected, str) or not isinstance(actual, str):
                raise ValueError('Expected test source and retained candidate must be text')
            if any(len(text.encode()) > MAX_FILE_BYTES for text in (expected, actual)):
                raise ValueError('Test contract source exceeds the existing text size limit')
            actual_hash = hashlib.sha256(actual.encode()).hexdigest()
            if hashes.get(name) != actual_hash:
                raise ValueError('Retained candidate hash missing or inconsistent: ' + name)
            try:
                row = test_contract(expected, actual, name)
            except (SyntaxError, ValueError, TypeError, RecursionError) as exc:
                raise ValueError('Invalid expected contract or unsupported AST size: ' + name) from exc
            contracts.append({**row, 'filename': name, 'candidate_sha256': actual_hash,
                'expected_sha256': hashlib.sha256(expected.encode()).hexdigest()})
    status = 'not_assessed' if not contracts else (
        'passed_selected_files' if all(row['passed'] for row in contracts) else 'failed_selected_files')
    return {'structural_readiness': structural,
        'structural_scope': 'Recorded flags only; historical source/cleanup claims are not reverified',
        'test_contract_status': status, 'test_contract_results': contracts,
        'contract_scope': 'Whole test AST comparison only; does not verify implementation behavior',
        'expected_contract_origin': 'Explicit caller input; not independently authenticated' if contracts else None,
        'implementation_correctness': 'not_verified', 'functional_execution': 'not_performed_by_this_assessment',
        'human_task_acceptance': 'not_recorded', 'application_authorized': False,
        'warning': 'Ready for review and matching tests do not establish task success or approval'}
