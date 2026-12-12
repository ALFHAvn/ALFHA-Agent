"""Trusted mocked proposals in disposable Git; no model or candidate calls."""
import ast
import copy
import hashlib
import json
import re
from pathlib import Path
import unittest

from git_checkpoints import SafetyError, _git, _source_snapshot
from region_request import build_region_request
from alfha.region_response import validate_region_response
import region_review as review
import test_region_review as fixtures

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / 'pilots/task_manager/stats_owned'


class FeedbackWireTests(unittest.TestCase):
    def test_installed_sdk_preserves_feedback_schema_and_generation_options(self):
        import httpx
        from ollama import Client
        plan=json.loads((ROOT/'evaluations/task_manager_stats_owned_feedback_plan.json').read_bytes())
        payload=copy.deepcopy(plan['template']['normalized_payload'])
        captured=[]
        def receive(request):
            captured.append(json.loads(request.content))
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop',
                'message':{'role':'assistant','content':'{}'}})
        client=Client(host='http://offline.invalid',transport=httpx.MockTransport(receive),
                      trust_env=False,timeout=180,headers={'Authorization':'ALFHA-OFFLINE-MOCK'})
        try:
            client.chat(**payload)
        finally:
            client.close()
        expected=copy.deepcopy(payload);expected['tools']=[]  # Existing SDK default.
        self.assertEqual(captured,[expected])
        context=json.loads(captured[0]['messages'][1]['content'])
        self.assertIn('contains no return statement',context['task'])
        self.assertIn('not None, commands, a status code',context['task'])
        self.assertEqual(context['initial_file_lines'],
                         json.loads(payload['messages'][1]['content'])['initial_file_lines'])
        pattern=captured[0]['format']['properties']['changes']['items']['properties']['new_lines']['items']['pattern']
        self.assertIsNotNone(re.fullmatch(pattern,'    return commands.add_parser("stats")'))
        self.assertIsNone(re.fullmatch(pattern,'    return\ncommands'))


class OwnedStatsTests(unittest.TestCase):
    setUp = fixtures.OfflineAdapterTests.setUp
    tearDown = fixtures.OfflineAdapterTests.tearDown

    def task(self, filename='stats_owned_task.json'):
        task = json.loads((ROOT / 'pilots/task_manager' / filename).read_bytes())
        for path in FIXTURE.iterdir():
            (self.root / path.name).write_bytes(path.read_bytes())
        (self.root / 'storage.py').write_bytes((ROOT / 'pilots/task_manager/storage.py').read_bytes())
        # Mock reference data; real preparation separately pins the preserved helper.
        (self.root / 'summary_reference.txt').write_bytes(b'Read-only trusted test reference\n')
        _git(self.root, 'add', *task['request']['authorized_files'])
        _git(self.root, '-c', 'user.name=Offline fixture', '-c',
             'user.email=fixture@example.invalid', 'commit', '--quiet', '-m', 'Owned API scaffold')
        task['request']['source_repository'] = str(self.root)
        return task

    def open(self, task_filename='stats_owned_task.json'):
        task = self.task(task_filename)
        handle = review.open_region_review(task['request'], task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def feedback_proposal(self, handle, *, correct=True):
        description=handle.report()['request']['description']
        marker='Prior unapplied replacements (reference data; use fresh region IDs):\n'
        prior=json.loads(description.split(marker,1)[1])
        # Explicit hand-authored test correction, never an independent model result.
        if correct:
            prior['stats_commands.py']=['def register_stats(commands):',
                "    return commands.add_parser('stats', help='Show task statistics')", '']
        return {'version':3,'changes':[{'operation':'replace_region','region_id':rid,
            'new_lines':prior[region['filename']]} for rid,region in handle.preview()['regions'].items()]}

    def test_feedback_mock_corrects_registration_and_preserves_exact_output(self):
        handle=self.open('stats_owned_feedback_task.json');before=_source_snapshot(self.root)
        result=handle.stage(json.dumps(self.feedback_proposal(handle)))
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['candidate_hashes']['stats_output.py'],
                         '486fd408ae1ac031f81ef416a3abf436a7d18663c2e84d9e71203ed88a95b20c')
        tree=ast.parse(result['final_files']['stats_commands.py'])
        returns=[node for node in ast.walk(tree) if isinstance(node,ast.Return)]
        self.assertEqual(len(returns),1)
        self.assertEqual(ast.unparse(returns[0].value),
                         "commands.add_parser('stats', help='Show task statistics')")
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertEqual(result['model_requests'],0);self.assertTrue(result['workspace_discarded'])

    def test_repeating_previous_error_is_not_api_completion(self):
        handle=self.open('stats_owned_feedback_task.json')
        result=handle.stage(json.dumps(self.feedback_proposal(handle,correct=False)))
        # Generic structural readiness cannot stand in for independent acceptance.
        self.assertTrue(result['ready_for_human_review'])
        tree=ast.parse(result['final_files']['stats_commands.py'])
        self.assertEqual([node for node in ast.walk(tree) if isinstance(node,ast.Return)],[])
        self.assertTrue(result['source_unchanged']);self.assertTrue(result['workspace_discarded'])

    def test_feedback_is_only_task_intervention_with_unchanged_acceptance(self):
        original=json.loads((ROOT/'evaluations/task_manager_stats_owned_plan.json').read_bytes())
        feedback=json.loads((ROOT/'evaluations/task_manager_stats_owned_feedback_plan.json').read_bytes())
        for key in ('model','presentation','generation_profile','operation_budget','maximum_requests',
                    'retries','selections','source_snapshot','acceptance_path','acceptance_sha256',
                    'protected_source_snapshots','authorization'):
            self.assertEqual(feedback[key],original[key])
        for key in ('source_repository','authorized_files','required_changed_files','validation_requirements'):
            self.assertEqual(feedback['request'][key],original['request'][key])
        self.assertEqual(feedback['template']['normalized_payload']['messages'][0],
                         original['template']['normalized_payload']['messages'][0])
        self.assertEqual(feedback['template']['normalized_payload']['format'],
                         original['template']['normalized_payload']['format'])
        self.assertIn('contains no return statement',feedback['request']['description'])
        self.assertIn('Current initial_file_lines still contain the original stubs',feedback['request']['description'])
        path=ROOT/feedback['acceptance_path']
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),feedback['acceptance_sha256'])

    def proposal(self, handle):
        # Deliberately hand-authored mock: never an independent model success.
        replacements = {
            'stats_commands.py': ['def register_stats(commands):',
                                  '    return commands.add_parser("stats")'],
            'stats_output.py': ['def print_stats(tasks):', '    total = len(tasks)',
                                '    completed = sum(1 for task in tasks if task["completed"])',
                                '    pending = total - completed',
                                '    print("Total: " + str(total))',
                                '    print("Pending: " + str(pending))',
                                '    print("Completed: " + str(completed))', '    return 0']}
        return {'version': 3, 'changes': [
            {'operation': 'replace_region', 'region_id': rid,
             'new_lines': replacements[region['filename']]}
            for rid, region in handle.preview()['regions'].items()]}

    def test_mock_response_stages_two_hooks_preserves_readonly_owner(self):
        handle = self.open(); before = _source_snapshot(self.root)
        payload = build_region_request(handle, generation_profile='bounded-direct',
                                       presentation='function-focused-v1')['payload']
        context = json.loads(payload['messages'][1]['content'])
        self.assertEqual(context['authorized_files']['main.py'], ['read'])
        self.assertEqual(context['authorized_files']['storage.py'], ['read'])
        self.assertEqual({r['filename'] for r in context['selected_regions'].values()},
                         {'stats_commands.py', 'stats_output.py'})
        raw = {'model': 'qwen3:4b', 'done': True, 'done_reason': 'stop', 'eval_count': 100,
               'message': {'role': 'assistant', 'content': json.dumps(self.proposal(handle))}}
        checked = validate_region_response(raw, model='qwen3:4b', generation_profile='bounded-direct')
        result = handle.stage(checked['text'])
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['budget_used'], 2)
        self.assertEqual(set(result['applied_temporary_paths']), {'stats_commands.py', 'stats_output.py'})
        for name in ('main.py', 'storage.py', 'README.md', 'summary_reference.md', 'summary_reference.txt'):
            self.assertEqual(result['final_files'][name], result['inspected_files'][name])
        for name, function in (('stats_commands.py', 'register_stats'), ('stats_output.py', 'print_stats')):
            source = result['final_files'][name]; tree = ast.parse(source)
            compile(tree, '<trusted-mock-static-only>', 'exec', dont_inherit=True)  # Never exec.
            self.assertEqual([n.name for n in tree.body if isinstance(n, ast.FunctionDef)], [function])
            prefix = result['inspected_files'][name].split('def ')[0]
            self.assertTrue(source.startswith(prefix))
        self.assertEqual(_source_snapshot(self.root), before)
        self.assertTrue(result['source_unchanged']); self.assertTrue(result['workspace_discarded'])
        self.assertEqual(result['model_requests'], 0)
        self.assertEqual(result['candidate_execution'], 'disabled')

    def test_embedded_newlines_in_second_hook_reject_entire_batch(self):
        handle = self.open(); before = _source_snapshot(self.root); doc = self.proposal(handle)
        doc['changes'][1]['new_lines'] = ['def print_stats(tasks):',
                                         '    print("Total: 0\nPending: 0\nCompleted: 0")']
        original = copy.deepcopy(doc)
        result = handle.stage(json.dumps(doc))
        diagnostic = result['resolution']['diagnostic']
        self.assertEqual(diagnostic['code'], 'invalid_line_array')
        self.assertEqual((diagnostic['filename'], diagnostic['element_index'], diagnostic['lf_count']),
                         ('stats_output.py', 1, 2))
        self.assertFalse(diagnostic['batch_applied']); self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['combined_diff'], '')
        self.assertEqual(result['applied_temporary_paths'], [])
        self.assertEqual(doc, original); self.assertEqual(_source_snapshot(self.root), before)
        self.assertTrue(result['workspace_discarded'])

    def test_missing_registration_is_incomplete_even_with_valid_output_edit(self):
        handle = self.open(); doc = self.proposal(handle); doc['changes'] = doc['changes'][1:]
        result = handle.stage(json.dumps(doc))
        self.assertFalse(result['ready_for_human_review'])
        self.assertIn('stats_commands.py', result['missing_required_changes'])
        self.assertTrue(result['source_unchanged']); self.assertTrue(result['workspace_discarded'])

    def test_root_parser_selection_is_not_authorized(self):
        task = self.task(); before = _source_snapshot(self.root)
        with self.assertRaises(SafetyError):
            review.open_region_review(task['request'], [{'filename': 'main.py', 'start_line': 8, 'end_line': 15}])
        self.assertEqual(_source_snapshot(self.root), before)

    def test_independent_behavior_criteria_and_trusted_wiring(self):
        original = json.loads((ROOT / 'pilots/task_manager/stats_acceptance.json').read_bytes())
        current = json.loads((ROOT / 'pilots/task_manager/stats_owned_acceptance.json').read_bytes())
        for key in ('functional_cases', 'preservation_cases', 'error_cases'):
            self.assertEqual(current[key], original[key])
        tree = ast.parse((FIXTURE / 'main.py').read_text(encoding='utf-8'))
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
        registration = next(n for n in main.body if isinstance(n, ast.Expr)
                            and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
                            and n.value.func.id == 'register_stats')
        parsing = next(n for n in main.body if isinstance(n, ast.Assign)
                       and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute)
                       and n.value.func.attr == 'parse_args')
        self.assertLess(registration.lineno, parsing.lineno)
        self.assertEqual(ast.unparse(registration.value), 'register_stats(commands)')
        self.assertIn('return print_stats(load_tasks(args.file))', ast.unparse(main))


if __name__ == '__main__':
    unittest.main()
