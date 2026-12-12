"""Offline review checklist; no source access, execution, or acceptance grants."""
import hashlib

from evaluations.contract_diagnostics import unittest_scaffolding_contract
from git_checkpoints import SafetyError, _path
from alfha.review_acceptance import assessment
from alfha.review_python import python_notes, MAX_BYTES


def checklist(report, expected_tests=None, preservation=None, findings=None, *, task_manager_requirements=False, list_only_search=False):
    """Baselines/import allowances are explicit caller inputs, never report claims."""
    if type(task_manager_requirements) is not bool:
        raise ValueError('Require an explicit boolean Task Manager review selection')
    if type(list_only_search) is not bool or task_manager_requirements and list_only_search:
        raise ValueError('Select one explicit boolean Task Manager requirement review')
    assessed = assessment(report, expected_tests)
    notes = python_notes(report)
    from alfha.review_findings import bind_findings
    attached=bind_findings(report,findings) if findings is not None else {'status':'not_selected'}
    selected = []
    if preservation is not None:
        if not isinstance(preservation, dict) or not preservation:
            raise ValueError('Require nonempty explicit preservation selections')
        request = report.get('request')
        scope = request.get('authorized_files') if isinstance(request, dict) else None
        files, hashes = report.get('final_files'), report.get('candidate_hashes')
        if any(not isinstance(value, dict) for value in (scope, files, hashes)):
            raise ValueError('Missing scoped candidate snapshots/hashes')
        for name, selection in preservation.items():
            try:
                _path(name)
            except (SafetyError, TypeError) as exc:
                raise ValueError('Invalid preservation filename') from exc
            ops = scope.get(name)
            if not isinstance(ops, list) or not {'read', 'modify'} <= set(op for op in ops if isinstance(op,str)):
                raise ValueError('Preservation requires recorded read/modify scope: '+name)
            if not isinstance(selection, dict) or set(selection) - {'baseline_source','allowed_import_additions'}:
                raise ValueError('Invalid explicit preservation selection')
            candidate = files.get(name)
            if not isinstance(candidate,str) or len(candidate.encode())>MAX_BYTES:
                raise ValueError('Missing or oversized candidate text')
            digest = hashlib.sha256(candidate.encode()).hexdigest()
            if hashes.get(name)!=digest:
                raise ValueError('Candidate hash mismatch: '+name)
            row = unittest_scaffolding_contract(selection.get('baseline_source'),candidate,name,
                allowed_import_additions=selection.get('allowed_import_additions',()))
            selected.append(row)
    request = report.get('request')
    description = request.get('description') if isinstance(request,dict) else None
    requirements = {'status':'human_review_required',
        'recorded_request':description if isinstance(description,str) else None,
        'instruction':'Inspect every requested effect and new-test assertion against the diff; no automatic semantic checklist is inferred.'}
    if task_manager_requirements:
        from task_manager_preparation import inspect_implementation, plan_implementation_revision
        observed = inspect_implementation(report)
        requirements.update(status=observed['status'], selected_check='task_manager_storage_advisory',
                            selected_check_result=observed,
                            revision_plan=plan_implementation_revision(report))
    if list_only_search:
        rows=notes['python_validation']['files']
        evidence=next((row for row in rows if row['filename']=='main.py'),None)
        conflicts=[row for row in notes['notes'] if row.get('code')=='cli_option_on_root_and_subparser'
                   and row.get('filename')=='main.py' and row.get('name')=='--search'
                   and row.get('subparser')=='list']
        available=evidence is not None and evidence['status']=='passed_static_only'
        requirements.update(status='unavailable' if not available else 'needs_revision' if conflicts else 'human_review_required',
            selected_check='explicit_task_manager_list_only_search_scope',
            selected_check_result={'status':'unavailable' if not available else 'conflict_observed' if conflicts else 'no_literal_duplicate_conflict_observed',
                'conflicts':conflicts if available else [],
                'diagnostics':([row['correction_hint'] for row in conflicts] if available else
                               ['Hash-checked parsable and compilable main.py evidence is unavailable; scope check did not pass.']),
                'scope':'Explicit caller requires --search only on list in main.py. Reuses bounded literal AST observations; absence of a duplicate is not proof of correct option placement or behavior. No task success or authority is granted.'})
    return {'scope':'Saved evidence only; no source freshness, execution or human acceptance verified',
        'structural_readiness':assessed['structural_readiness'],
        'python_warnings':notes['notes'], 'python_unavailable':notes['unavailable'],
        'python_validation':notes['python_validation'],
        'public_api_review':notes.get('public_api_review'),
        'test_contract_status':assessed['test_contract_status'],
        'test_contract_results':assessed['test_contract_results'],
        'test_preservation_status':('not_selected' if not selected else
            'passed_structure_only' if all(row['passed'] for row in selected) else 'failed_or_unavailable'),
        'test_preservation_results':selected,
        'owner_findings':attached,
        'requirements_review':requirements,
        'implementation_correctness':'not_verified', 'functional_execution':'not_performed',
        'human_task_acceptance':'not_recorded', 'application_authorized':False,
        'reminder':'Preserved APIs/scaffolding and matching test contracts do not establish correct behavior.'}
