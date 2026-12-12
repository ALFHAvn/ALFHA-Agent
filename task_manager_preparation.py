"""Offline Task Manager request data and proposed ranges, never a live plan or grant."""
import ast
import copy
import json
import hashlib
from pathlib import Path

from coding_workflow import validate_request
from git_checkpoints import SafetyError

SPEC = Path(__file__).resolve().parent/'pilots/task_manager/task_request.json'


def inspect_implementation(report):
    """Opt-in Task Manager requirement observations; never execute candidate text.

    Direct helper calls are evidence for review, not control-flow or durability
    proof. Embedded paths, verdicts and authorizations are never consumed.
    """
    from alfha.review_python import MAX_BYTES, MAX_NODES
    name = 'storage.py'
    result = {'status': 'unavailable', 'candidate_sha256': None, 'observations': {},
              'diagnostics': [], 'implementation_correctness': 'not_verified',
              'functional_execution': 'not_performed', 'application_authorized': False,
              'limitation': 'Direct calls do not prove execution order, helper identity, correct control flow or persisted state.'}
    try:
        if not isinstance(report, dict):
            raise ValueError('Require a retained report')
        files, hashes, request = (report.get(key) for key in ('final_files', 'candidate_hashes', 'request'))
        scope = request.get('authorized_files') if isinstance(request, dict) else None
        if not all(isinstance(value, dict) for value in (files, hashes, scope)):
            raise ValueError('Missing retained snapshots, hashes or recorded scope')
        if scope.get(name) != ['read', 'modify']:
            raise ValueError('Require recorded storage.py read/modify scope')
        text = files.get(name)
        if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_BYTES:
            raise ValueError('Missing or oversized storage.py snapshot')
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        if hashes.get(name) != digest:
            raise ValueError('Candidate hash mismatch: storage.py')
        tree = ast.parse(text)
        if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
            raise ValueError('Candidate exceeds AST review limit')
        result['candidate_sha256'] = digest
        definitions = [node for node in tree.body
                       if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == 'complete_task']
        if len(definitions) != 1:
            result['status'] = 'needs_revision'
            result['diagnostics'].append('Keep exactly one module-level complete_task(path, task_id) definition.')
            return result
        function = definitions[0]
        args = function.args
        signature = (isinstance(function, ast.FunctionDef) and not function.decorator_list
                     and [arg.arg for arg in args.args] == ['path', 'task_id']
                     and not (args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults))
        nodes = []
        def visit(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                return
            nodes.append(node)
            for child in ast.iter_child_nodes(node):
                visit(child)
        for statement in function.body:
            visit(statement)
        def call_lines(helper, arguments):
            return [node.lineno for node in nodes if isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name) and node.func.id == helper
                    and not node.keywords and len(node.args) == len(arguments)
                    and all(isinstance(arg, ast.Name) and arg.id == expected
                            for arg, expected in zip(node.args, arguments))]
        loads = call_lines('load_tasks', ['path'])
        saves = call_lines('save_tasks', ['path', 'tasks'])
        result['observations'] = {'expected_signature': signature,
                                  'function_range': [function.lineno, function.end_lineno],
                                  'true_return_lines': [node.lineno for node in nodes if isinstance(node, ast.Return)
                                      and isinstance(node.value, ast.Constant) and node.value.value is True],
                                  'load_tasks_path_call_lines': loads,
                                  'save_tasks_path_tasks_call_lines': saves}
        if not signature:
            result['diagnostics'].append('Preserve the undecorated synchronous complete_task(path, task_id) signature.')
        if not loads:
            result['diagnostics'].append('No direct load_tasks(path) call observed in complete_task; review loading existing state.')
        if not saves:
            result['diagnostics'].append('No direct save_tasks(path, tasks) call observed in complete_task. '
                'The requested feature must persist the updated tasks before returning True; an in-memory completed flag is insufficient. '
                'Keep missing-ID paths free of writes. If using equivalent code, provide independent persistence evidence.')
        result['status'] = 'needs_revision' if result['diagnostics'] else 'human_review_required'
    except (ValueError, SyntaxError, UnicodeError, RecursionError) as exc:
        result['status'] = 'unavailable'
        result['diagnostics'].append(str(exc))
    return result


def plan_implementation_revision(report):
    """Bounded, advisory repair plan from exact saved bytes; no proposed code.

    Locations refer to the retained candidate, not a fresh source/edit capability.
    This deliberately handles only the confirmed missing-save pattern.
    """
    reviewed = inspect_implementation(report)
    plan = {'status': 'manual_review_required', 'candidate_sha256': reviewed['candidate_sha256'],
            'locations_basis': 'Retained candidate only; not current source or authorized edit regions',
            'suggested_review_scope': None, 'steps': [], 'verification_obligations': [],
            'generation_authorized': False, 'execution_authorized': False,
            'source_application': False, 'functional_correctness': 'not_verified'}
    observed = reviewed['observations']
    if reviewed['status'] == 'unavailable':
        plan['status'] = 'unavailable'
        return plan
    from alfha.review_python import python_notes
    if any(note['code'] == 'true_return_scope_widened' and note.get('filename') == 'storage.py'
           and note.get('name') == 'complete_task' for note in python_notes(report)['notes']):
        plan['review_reason'] = ('Success-return scope differs from the saved baseline. Review ID matching, '
            'empty/missing-task paths and fallback returns before planning a minimal persistence repair.')
        return plan
    if (not observed.get('expected_signature') or not observed.get('load_tasks_path_call_lines')
            or not observed.get('true_return_lines')):
        return plan
    if observed['save_tasks_path_tasks_call_lines']:
        # A call in dead code or after return is not a reason to declare success.
        return plan
    plan.update(status='proposed_for_human_review',
                suggested_review_scope={'filename': 'storage.py',
                    'function': 'complete_task', 'candidate_line_range': observed['function_range'],
                    'success_return_lines': observed['true_return_lines']},
                steps=[
                    'Inspect each matched-ID branch and its successful return; preserve exact ID comparison and existing state loading.',
                    'Plan persistence of the updated list through the existing save helper on the matched path before success. Do not modify other fields or unrelated tasks.',
                    'Keep missing-ID paths free of saves or storage creation; preserve propagation of load/save errors.',
                    'After owner review, prepare only a freshly authorized isolated edit; do not reuse these candidate line numbers as source authorization.',
                ], verification_obligations=[
                    {'requirement': 'Persistence before every successful return', 'status': 'unverified',
                     'evidence_needed': 'Review branch ordering, helper arguments and bindings, then separately approved Docker storage observations.'},
                    {'requirement': 'Exact ID, repeated completion, preserved fields/tasks/order', 'status': 'unverified',
                     'evidence_needed': 'Inspect the repaired diff and independently grade fixed storage cases if separately approved.'},
                    {'requirement': 'Missing IDs and invalid storage do not overwrite data', 'status': 'unverified',
                     'evidence_needed': 'Review failure paths and separately approved checks of unchanged bytes or absent storage.'},
                ])
    return plan


def inspect_preservation(report, baseline_source):
    """Recompute an opt-in check from saved bytes, never follow report paths."""
    from evaluations.contract_diagnostics import unittest_scaffolding_contract
    name='test_storage.py'
    if (not isinstance(report,dict) or not isinstance(report.get('final_files'),dict)
            or not isinstance(report.get('candidate_hashes'),dict)):
        raise SafetyError('Missing candidate evidence maps')
    candidate=report.get('final_files',{}).get(name)
    declared=report.get('candidate_hashes',{}).get(name)
    if not isinstance(candidate,str) or hashlib.sha256(candidate.encode()).hexdigest()!=declared:
        raise SafetyError('Missing candidate snapshot or mismatched candidate hash')
    return unittest_scaffolding_contract(baseline_source,candidate,name,
        allowed_import_additions=[['storage','complete_task']])


def main(argv=None):
    """Owner-selected saved report and baseline only; no source discovery."""
    import argparse
    from review_report import load_report
    parser=argparse.ArgumentParser(description='Offline Task Manager scaffolding review; no execution')
    parser.add_argument('report')
    parser.add_argument('--baseline',help='Explicit original test_storage.py snapshot')
    parser.add_argument('--implementation',action='store_true',help='Advisory storage requirement review only; no baseline or execution')
    args=parser.parse_args(argv)
    if args.implementation and args.baseline:
        parser.error('--implementation does not read a baseline')
    if not args.implementation and not args.baseline:
        parser.error('--baseline is required for test preservation review')
    try:
        if args.implementation:
            result=inspect_implementation(load_report(args.report))
            print(json.dumps(result,ensure_ascii=True,indent=2))
            return 0 if result['status']=='human_review_required' else 2
        with Path(args.baseline).open('rb') as stream:data=stream.read(256001)
        if len(data)>256000:raise SafetyError('Baseline exceeds size limit')
        result=inspect_preservation(load_report(args.report),data.decode('utf-8'))
        print(json.dumps(result,ensure_ascii=True,indent=2))
        return 0 if result['passed'] else 2
    except (OSError,ValueError,TypeError,UnicodeError,SafetyError) as exc:
        print(json.dumps({'passed':False,'error':str(exc)},ensure_ascii=True))
        return 2


def business_request(source_repository):
    """Explicit trusted fixture; never strips instructions from arbitrary user text."""
    with SPEC.open('rb') as stream:data=stream.read(65537)
    if len(data)>65536:raise SafetyError('Task specification exceeds size limit')
    spec=json.loads(data)
    return copy.deepcopy(validate_request({**spec,'source_repository':str(source_repository)}))


def implementation_request(source_repository):
    """Explicit narrower phase fixture; no prior candidate or approval is reused."""
    path=SPEC.parent/'implementation_request.json'
    with path.open('rb') as stream:data=stream.read(65537)
    if len(data)>65536:raise SafetyError('Task specification exceeds size limit')
    return validate_request({**json.loads(data),'source_repository':str(source_repository)})


def persistence_followup_request(source_repository):
    """Explicit review feedback for a fresh original-stub copy, not a live grant."""
    request = implementation_request(source_repository)
    request['description'] += (
        '\nReview feedback from the prior failed implementation: it loaded tasks and '
        'changed completed in memory, but omitted saving; returning True alone did not '
        'deliver persistence. Address that specific omission in this fresh implementation. '
        'Before producing the JSON, check these obligations: load existing tasks; match '
        'the exact ID; change only its completed flag; persist the updated list through '
        'the existing save helper before the successful return; return False without '
        'writing on a missing ID. Keep error propagation and all unrelated state intact. '
        'Do not output this checklist or an explanation: return only the required region JSON. '
        'A static helper-call observation is not proof of functionality; no tests will run.'
    )
    return validate_request(request)


def implementation_ranges(contents):
    """Same explicit original function range; no test editing region is supplied."""
    selection=proposed_ranges(contents)['selections'][0]
    return [selection]


def proposed_ranges(contents):
    """Data-only suggestion requiring owner review, not filesystem authorization."""
    module=contents.get('storage.py');tests=contents.get('test_storage.py')
    if not isinstance(module,str) or not isinstance(tests,str) or len(module.encode())>256000 or len(tests.encode())>256000:
        raise SafetyError('Require bounded explicit source text')
    tree=ast.parse(module)
    functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='complete_task']
    if len(functions)!=1 or functions[0].decorator_list:
        raise SafetyError('Require one undecorated top-level complete_task function')
    function=functions[0]
    return {'status':'proposed_for_owner_review','generation_authorized':False,'source_application':False,
        'changes_from_previous_scope':'Whole function instead of body-only; whole test module retained with separate preservation review',
        'selections':[{'filename':'storage.py','start_line':function.lineno,'end_line':function.end_lineno},
                      {'filename':'test_storage.py','start_line':1,'end_line':len(tests.split('\n'))}],
        'test_preservation':{'check':'unittest_scaffolding_contract','allowed_import_additions':[['storage','complete_task']]},
        'limitation':'No generated response or runtime correctness evidence; suggestions do not read files or grant work'}


if __name__=='__main__':
    raise SystemExit(main())
