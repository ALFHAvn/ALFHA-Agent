"""Offline, owner-authored requirements handoff. No generation or execution API."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path

from coding_workflow import validate_request
from git_checkpoints import MAX_FILE_BYTES, SafetyError
from proposal_protocol import MAX_OPERATIONS, strict_json
from resource_readiness import check_readiness, workload_guard
from review_audit import _observe
from alfha.review_python import MAX_NODES
from selected_regions import prepare_regions

MAX_BYTES = 65536
METHODS = {'static_review', 'functional_test', 'manual_review'}


def review_plan(document, report):
    """Map saved snapshots to owner requirements, without marking them satisfied."""
    plan = prepare_plan(document)
    if not isinstance(report, dict) or report.get('request') != plan['request']:
        raise SafetyError('Saved report request must exactly match the selected owner plan')
    snapshots, hashes, baseline = (report.get(key) for key in
                                   ('final_files', 'candidate_hashes', 'inspected_files'))
    if any(not isinstance(value, dict) for value in (snapshots, hashes, baseline)):
        raise SafetyError('Require retained candidate snapshots, hashes and inspection snapshots')
    scope = plan['request']['authorized_files']
    if any(name not in scope for name in snapshots):
        raise SafetyError('Saved candidate includes files outside the selected plan')
    evidence = {}
    for name in scope:
        text, original = snapshots.get(name), baseline.get(name)
        if (not isinstance(text, str) or len(text.encode()) > MAX_FILE_BYTES or
                hashes.get(name) != hashlib.sha256(text.encode()).hexdigest()):
            evidence[name] = {'status': 'candidate_unavailable_or_hash_mismatch', 'changed': None}
        elif not isinstance(original, str) or len(original.encode()) > MAX_FILE_BYTES:
            evidence[name] = {'status': 'baseline_unavailable', 'changed': None}
        else:
            evidence[name] = {'status': 'saved_candidate_hash_matches', 'changed': text != original,
                              'candidate_sha256': hashes[name]}
    plan['status'] = 'saved_evidence_review_only'
    plan['source_state'] = 'not_reverified'
    for row in plan['requirements']:
        row['file_evidence'] = {name: copy.deepcopy(evidence[name]) for name in row['files']}
        row['review_next'] = ('Restore missing/inconsistent saved evidence before review'
                              if any(evidence[name]['changed'] is None for name in row['files'])
                              else 'Inspect the diff and verify this requirement; changed files do not prove completion')
    plan['functional_evidence'] = 'not_assessed; embedded pass claims are not consumed'
    return plan


def prepare_plan(document):
    """Validate declared scope; never infer requirements or certify correctness."""
    if not isinstance(document, dict) or set(document) != {'request', 'requirements'}:
        raise SafetyError('Require exactly request and requirements')
    request = validate_request(document['request'])
    files = request['authorized_files']
    if any('read' not in ops or not set(ops) <= {'read', 'modify'} for ops in files.values()):
        raise SafetyError('This handoff supports explicit read and optional modify only')
    rows = document['requirements']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 20:
        raise SafetyError('Require 1 to 20 explicit acceptance requirements')
    seen, covered, result = set(), set(), []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'id', 'description', 'files', 'verification'}:
            raise SafetyError('Each requirement needs exactly id, description, files, verification')
        identity, description = row['id'], row['description']
        if (not isinstance(identity, str) or not identity.isascii() or
                not identity.replace('_', '').isalnum() or len(identity) > 40 or identity in seen):
            raise SafetyError('Requirement IDs must be unique ASCII letters/digits/underscores, maximum 40')
        if not isinstance(description, str) or not description.strip() or len(description) > 2000:
            raise SafetyError('Require a nonempty requirement description, maximum 2000 characters')
        paths, methods = row['files'], row['verification']
        if (not isinstance(paths, list) or not paths or
                any(not isinstance(p, str) or p not in files for p in paths) or len(set(paths)) != len(paths)):
            raise SafetyError('Requirement files must be unique explicitly authorized paths')
        if (not isinstance(methods, list) or not methods or
                any(not isinstance(m, str) or m not in METHODS for m in methods) or len(set(methods)) != len(methods)):
            raise SafetyError('Verification must select unique static_review, functional_test or manual_review')
        seen.add(identity)
        covered.update(paths)
        result.append({**copy.deepcopy(row), 'status': 'not_verified',
                       'functional_execution': 'separate_authorization_required' if 'functional_test' in methods else 'not_planned'})
    missing = sorted(n for n, ops in files.items() if 'modify' in ops and n not in covered)
    if missing:
        raise SafetyError('Mutable files without acceptance requirements: ' + ', '.join(missing))
    return {'schema_version': 1, 'request': request, 'requirements': result,
            'status': 'owner_plan_only', 'source_state': 'not_inspected',
            'operation_budget': MAX_OPERATIONS, 'generation_authorized': False,
            'execution_authorized': False, 'source_application_authorized': False,
            'next_steps': ['Inspect authorized files and verify source state in the existing isolated workflow',
                           'Review this requirement mapping before separately authorizing generation',
                           'Review retained diff against every requirement; static checks do not prove behavior',
                           'Obtain separate authorization for supported candidate execution or source application']}


def _inspect_source(request, paths):
    with workload_guard('regression'):
        readiness = check_readiness('regression')
        if readiness.get('ready') is not True:
            raise SafetyError('Function range inspection requires resource readiness: '
                              + json.dumps(readiness, ensure_ascii=True))
        _, snapshot, contents = _observe(request['source_repository'], paths)
    if len(json.dumps({'request': request, 'contents': contents}, ensure_ascii=True).encode()) > MAX_BYTES:
        raise SafetyError('Selected source exceeds the offline review context limit')
    return snapshot, contents


def _definitions(filename, text):
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        raise SafetyError(f'Cannot inspect {filename} at line {exc.lineno}: {exc.msg}') from exc
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise SafetyError(f'{filename} exceeds the review AST limit')
    return [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]


def _selection(filename, function):
    return {'filename': filename, 'start_line': function.lineno, 'end_line': function.end_lineno}


def inspect_function_ranges(document):
    """Find whole-function selection candidates in explicitly scoped Python files."""
    plan = prepare_plan(document)
    request = plan['request']
    paths = [name for name, operations in request['authorized_files'].items()
             if name.endswith('.py') and 'modify' in operations]
    if not paths:
        raise SafetyError('Function range inspection needs an explicitly mutable Python file')
    snapshot, contents = _inspect_source(request, paths)
    ranges = {filename: [
        {'function': node.name, 'selection': _selection(filename, node)}
        for node in _definitions(filename, text) if not node.decorator_list
    ] for filename, text in contents.items()}
    plan.update(status='owner_plan_with_function_ranges', source_state='inspected_for_ranges',
                starting_commit=snapshot['head'], function_ranges=ranges)
    return plan


def prepare_function_task(document, selected):
    """Turn explicit function names into the ordinary coding review task format."""
    request = prepare_plan(document)['request']
    if 'tool_policy' in request:
        raise SafetyError('Function tasks use the structured region interface')
    scope = request['authorized_files']
    if not 1 <= len(selected) <= MAX_OPERATIONS:
        raise SafetyError(f'Select one to {MAX_OPERATIONS} functions')
    paths = set()
    for filename, name in selected:
        if filename in paths or not filename.endswith('.py') or 'modify' not in scope.get(filename, []):
            raise SafetyError('Select one function per distinct explicitly mutable Python file')
        if not name.isidentifier():
            raise SafetyError('Use an exact Python function name')
        paths.add(filename)
    required = request.get('required_changed_files', [name for name, ops in scope.items() if 'modify' in ops])
    if not set(required) <= paths:
        raise SafetyError('Select a function in every required changed file')
    snapshot, contents = _inspect_source(request, scope)
    selections = []
    for filename, name in selected:
        matches = [node for node in _definitions(filename, contents[filename]) if node.name == name]
        if len(matches) != 1 or matches[0].decorator_list:
            raise SafetyError(f'{filename} needs one undecorated module-level definition named {name}')
        selections.append(_selection(filename, matches[0]))
    session = prepare_regions(request, contents, snapshot, selections)
    try:
        binding = {'starting_commit': snapshot['head'], 'file_hashes': session.view()['file_hashes']}
    finally:
        session.cancel()
    return {'request': request, 'selections': selections, 'source_binding': binding}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='Owner-selected JSON containing request and requirements')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--report', help='Optional exact saved review report; no source files are opened')
    mode.add_argument('--function-ranges', action='store_true',
                      help='List candidate selections for explicitly mutable Python files')
    mode.add_argument('--select-function', action='append', nargs=2, metavar=('FILE', 'FUNCTION'),
                      help='Emit a coding review task for explicit function names; repeat per file')
    args = parser.parse_args(argv)
    try:
        with Path(args.document).open('rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise SafetyError('Plan input exceeds 65536 bytes')
        document = strict_json(raw.decode('utf-8'))
        if args.report:
            from review_report import load_report
            plan = review_plan(document, load_report(args.report))
        elif args.select_function:
            plan = prepare_function_task(document, args.select_function)
        elif args.function_ranges:
            plan = inspect_function_ranges(document)
        else:
            plan = prepare_plan(document)
    except (SafetyError, ValueError, OSError) as exc:
        print(json.dumps({'status': 'rejected', 'error': str(exc)}, ensure_ascii=True))
        return 2
    print(json.dumps(plan, indent=2, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
