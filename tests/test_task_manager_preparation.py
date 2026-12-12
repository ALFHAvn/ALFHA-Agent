"""Business-only request and static preservation checks; candidate code is data."""
import ast
import copy
import json
import hashlib
import io
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluations.contract_diagnostics import unittest_scaffolding_contract
from git_checkpoints import SafetyError
from task_manager_preparation import business_request,proposed_ranges
from task_manager_preparation import inspect_preservation,main
from task_manager_preparation import implementation_request,implementation_ranges

BASE='''import unittest
from storage import load_tasks

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.path = "fixture-only"
    def test_existing(self):
        self.assertEqual(1, 1)

if __name__ == '__main__':
    unittest.main()
'''
NEW='''    def test_new(self):
        self.assertTrue(True)

'''


def appended():
    return BASE.replace('from storage import load_tasks','from storage import load_tasks, complete_task').replace(
        "if __name__ == '__main__':",NEW+"if __name__ == '__main__':")


class CompleteNoopFixtureTests(unittest.TestCase):
    def test_existing_region_and_noop_expectations_are_fixed_and_noncanonical(self):
        from tests.test_task_manager_rename_profile import files
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/complete_noop'
        task=json.loads((fixture/'task.json').read_bytes());acceptance=json.loads((fixture/'acceptance.json').read_bytes())
        source=files()['storage.py'];selection=task['selections'][0]
        self.assertEqual(source.splitlines()[selection['start_line']-1:selection['end_line']],
            ["            task['completed'] = True",'            save_tasks(path, tasks)','            return True'])
        self.assertEqual(task['request']['authorized_files']['main.py'],['read'])
        self.assertEqual(len(acceptance['cases']),7)
        self.assertEqual(sum(len(c['calls']) for c in acceptance['cases']),8)
        noop=next(c for c in acceptance['cases'] if c['id']=='already_completed_preserves_bytes')
        self.assertTrue(noop['require_unchanged_bytes'])
        self.assertNotEqual(noop['initial_storage_utf8'],json.dumps(json.loads(noop['initial_storage_utf8']),indent=2,ensure_ascii=False)+'\n')
        self.assertFalse(acceptance['execution_authorized'])
        pending=acceptance['cases'][0]
        ids=[t['id'] for t in json.loads(pending['initial_storage_utf8'])]
        self.assertNotEqual(ids,sorted(ids))
        self.assertEqual([t['id'] for t in pending['expected_final_json']],ids)

    def test_save_failure_no_save_trap_and_rename_regression_are_independent(self):
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager'
        acceptance=json.loads((fixture/'complete_noop/acceptance.json').read_bytes())
        before=json.loads((fixture/'rename/acceptance.json').read_bytes())
        previous=next(c for c in before['cases'] if c['id']=='rename_first').copy()
        previous['id']='rename_regression'
        self.assertEqual(acceptance['cases'][-1],previous)
        self.assertEqual(acceptance['rename_regression_source_sha256'],hashlib.sha256((fixture/'rename/acceptance.json').read_bytes()).hexdigest())
        error,noop=acceptance['required_api_checks']
        self.assertEqual((error['expected_save_calls'],error['expected_return'],error['expected_exception_type']),(1,None,'OSError'))
        self.assertEqual((noop['expected_save_calls'],noop['expected_return'],noop['expected_exception_type']),(0,True,None))


class RenameFixtureTests(unittest.TestCase):
    def test_trusted_cli_registers_and_dispatches_rename_on_existing_parser(self):
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/rename'
        tree=ast.parse((fixture/'main.py').read_text())
        registrations=[n for n in ast.walk(tree) if isinstance(n,ast.Assign)
            and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute)
            and n.value.func.attr=='add_parser' and n.value.args
            and isinstance(n.value.args[0],ast.Constant) and n.value.args[0].value=='rename']
        self.assertEqual(len(registrations),1)
        self.assertEqual(ast.unparse(registrations[0].value.func.value),'commands')
        variable=registrations[0].targets[0].id
        args=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
              and isinstance(n.func,ast.Attribute) and n.func.attr=='add_argument'
              and isinstance(n.func.value,ast.Name) and n.func.value.id==variable]
        self.assertEqual(args,['task_id','new_title'])
        calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)
               and isinstance(n.func,ast.Name) and n.func.id=='rename_task']
        self.assertEqual(len(calls),1)
        self.assertEqual([ast.unparse(a) for a in calls[0].args],['args.file','args.task_id','args.new_title'])
        self.assertEqual(sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
                         and n.func.attr=='parse_args' for n in ast.walk(tree)),1)

    def test_selected_scope_and_independent_noop_failure_cases_stay_separate(self):
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/rename'
        task=json.loads((fixture/'task.json').read_bytes());acceptance=json.loads((fixture/'acceptance.json').read_bytes())
        source=(fixture/'storage.py').read_text();selection=task['selections'][0]
        function=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='rename_task')
        self.assertEqual([a.arg for a in function.args.args],['path','task_id','new_title'])
        self.assertEqual(source.splitlines()[selection['start_line']-1],'            raise NotImplementedError()')
        self.assertEqual(selection['start_line'],selection['end_line'])
        self.assertGreater(function.body[-1].lineno,selection['end_line'])
        self.assertEqual(task['request']['authorized_files']['main.py'],['read'])
        self.assertEqual(len(acceptance['cases']),10)
        self.assertEqual(sum(len(c['calls']) for c in acceptance['cases']),11)
        same=next(c for c in acceptance['cases'] if c['id']=='same_title')
        self.assertTrue(same['require_unchanged_bytes'])
        self.assertNotEqual(same['initial_storage_utf8'],json.dumps(json.loads(same['initial_storage_utf8']),indent=2,ensure_ascii=False)+'\n')
        self.assertEqual(acceptance['required_api_checks'][0]['expected_exception_type'],'OSError')
        self.assertFalse(acceptance['execution_authorized'])
        self.assertNotIn('expected_final_json',task['request']['description'])


class ScaffoldingTests(unittest.TestCase):
    def check(self,text,**kwargs):
        return unittest_scaffolding_contract(BASE,text,'test_storage.py',**kwargs)

    def test_valid_append_and_explicit_import_addition(self):
        candidate=appended();before=copy.deepcopy(candidate)
        result=self.check(candidate,allowed_import_additions=[('storage','complete_task')])
        self.assertTrue(result['passed'])
        self.assertEqual(result['baseline_test_count'],1)
        self.assertEqual(result['added_test_methods'],['StorageTests.test_new'])
        self.assertEqual(result['functional_correctness'],'not_verified')
        self.assertEqual(candidate,before)

    def test_new_tests_are_not_verified_by_preservation(self):
        candidate=appended().replace('self.assertTrue(True)','pass')
        self.assertTrue(self.check(candidate,allowed_import_additions=[('storage','complete_task')])['passed'])

    def test_import_addition_requires_explicit_permission(self):
        self.assertFalse(self.check(appended())['passed'])
        separate=BASE.replace('class StorageTests', 'from storage import complete_task\n\nclass StorageTests')
        self.assertTrue(self.check(separate,allowed_import_additions=[('storage','complete_task')])['passed'])

    def test_deleted_setup_changed_assertion_and_removed_import_fail(self):
        for candidate in (BASE.replace('    def setUp(self):\n        self.path = "fixture-only"\n',''),
                          BASE.replace('self.assertEqual(1, 1)','self.assertEqual(1, 2)'),
                          BASE.replace('import unittest\n','')):
            result=self.check(candidate)
            self.assertFalse(result['passed'])
            self.assertIn('baseline_module_scaffolding_changed',[d['code'] for d in result['diagnostics']])

    def test_duplicate_class_method_or_import_rejected(self):
        candidates=(BASE+'\nclass StorageTests(unittest.TestCase):\n    pass\n',
            BASE.replace("if __name__ == '__main__':",'    def test_existing(self):\n        pass\n\n'+"if __name__ == '__main__':"),
            appended().replace('import unittest','from storage import complete_task\nimport unittest'))
        for candidate in candidates:
            self.assertFalse(self.check(candidate,allowed_import_additions=[('storage','complete_task')])['passed'])

    def test_class_bases_decorators_and_module_code_cannot_change(self):
        for candidate in (BASE.replace('unittest.TestCase','other.TestCase'),
                          BASE.replace('class StorageTests','@decorate\nclass StorageTests'),
                          BASE+'\nStorageTests = None\n'):
            self.assertFalse(self.check(candidate)['passed'])

    def test_added_skipped_test_and_new_top_level_code_fail(self):
        for candidate in (appended().replace('    def test_new','    @unittest.skip("skip")\n    def test_new'),
                          appended()+'\nprint("must not execute")\n'):
            self.assertFalse(self.check(candidate,allowed_import_additions=[('storage','complete_task')])['passed'])

    def test_malformed_actual_or_unsupported_baseline_fails_closed(self):
        result=self.check('    def test_x(self):\n        pass\n')
        self.assertFalse(result['passed'])
        self.assertEqual(result['diagnostics'][0]['code'],'candidate_parse_error')
        result=unittest_scaffolding_contract('x=1\n','x=1\n','test_x.py')
        self.assertFalse(result['passed']);self.assertEqual(result['status'],'unavailable')

    def test_size_invalid_import_spec_and_rebinding_fail_closed(self):
        self.assertFalse(self.check('#'*256001)['passed'])
        for spec in ([('storage',)],'storage', [('storage','load_tasks'),('storage','load_tasks')]):
            self.assertFalse(self.check(BASE,allowed_import_additions=spec)['passed'])
        self.assertFalse(self.check(BASE,allowed_import_additions=[('other','load_tasks')])['passed'])

    def test_pure_check_never_reads_or_executes_source(self):
        candidate=appended().replace('self.assertTrue(True)','raise RuntimeError("Never run")')
        with patch('builtins.open',side_effect=AssertionError('No file access')):
            result=self.check(candidate,allowed_import_additions=[('storage','complete_task')])
        self.assertTrue(result['passed'])


class TaskManagerRequestTests(unittest.TestCase):
    def test_business_spec_has_no_protocol_instruction_and_exact_file_scope(self):
        request=business_request(Path.cwd()/'workspace/task-manager-pilot')
        text=request['description'].lower()
        for fragment in ('version=','version 2','replace_lines','region_id','return one strict'):
            self.assertNotIn(fragment,text)
        self.assertIn('json',text)
        self.assertIn('case-sensitive',text)
        self.assertIn('without modifying or creating',text)
        self.assertEqual({n for n,ops in request['authorized_files'].items() if 'modify' in ops},
                         {'storage.py','test_storage.py'})
        self.assertFalse(request['validation_requirements']['docker_execution'])

    def test_explicit_absolute_source_and_no_task_mutation(self):
        with self.assertRaises(SafetyError):business_request('relative')
        first=business_request(Path.cwd());first['authorized_files'].clear()
        self.assertEqual(len(business_request(Path.cwd())['authorized_files']),4)

    def test_proposed_whole_function_range_includes_def_and_is_not_authorization(self):
        root=Path('pilots/task_manager')
        contents={n:(root/n).read_text() for n in ('storage.py','test_storage.py')}
        proposed=proposed_ranges(contents)
        selected=proposed['selections'][0];lines=contents['storage.py'].split('\n')
        self.assertTrue(lines[selected['start_line']-1].startswith('def complete_task('))
        self.assertEqual(lines[selected['end_line']-1],"    raise NotImplementedError('Task completion is not implemented')")
        self.assertFalse(proposed['generation_authorized'])
        self.assertFalse(proposed['source_application'])

    def test_ambiguous_or_decorated_function_not_silently_selected(self):
        for module in ('def complete_task(): pass\ndef complete_task(): pass\n',
                       '@decorate\ndef complete_task(): pass\n'):
            with self.assertRaises(SafetyError):proposed_ranges({'storage.py':module,'test_storage.py':'pass\n'})


class SavedReviewTests(unittest.TestCase):
    def test_implementation_phase_narrows_scope_without_changing_original_task(self):
        root=Path.cwd()/'workspace/task-manager-pilot'
        original=business_request(root)
        phase=implementation_request(root)
        self.assertEqual(phase['required_changed_files'],['storage.py'])
        self.assertEqual(phase['authorized_files']['storage.py'],['read','modify'])
        for name in ('main.py','test_storage.py','README.md'):
            self.assertEqual(phase['authorized_files'][name],['read'])
        self.assertEqual(business_request(root),original)
        phase['authorized_files']['test_storage.py'].append('modify')
        self.assertEqual(implementation_request(root)['authorized_files']['test_storage.py'],['read'])
        with self.assertRaises(SafetyError):implementation_request('relative')

    def test_implementation_range_is_only_original_whole_function(self):
        root=Path(__file__).resolve().parent.parent/'pilots/task_manager'
        contents={name:(root/name).read_text() for name in ('storage.py','test_storage.py')}
        selected=implementation_ranges(contents)
        self.assertEqual(selected,[{'filename':'storage.py','start_line':55,'end_line':61}])
        with self.assertRaises(SafetyError):implementation_ranges({'storage.py':'def complete_task(): pass\ndef complete_task(): pass','test_storage.py':''})

    def test_hash_bound_snapshot_and_explicit_import(self):
        source=BASE.replace('import load_tasks','import load_tasks, complete_task')
        report={'final_files':{'test_storage.py':source},
                'candidate_hashes':{'test_storage.py':hashlib.sha256(source.encode()).hexdigest()}}
        result=inspect_preservation(report,BASE)
        self.assertTrue(result['passed'])
        self.assertEqual(result['functional_correctness'],'not_verified')
        report['candidate_hashes']['test_storage.py']='wrong'
        with self.assertRaises(SafetyError):inspect_preservation(report,BASE)

    def test_missing_or_malformed_snapshot_fails_closed(self):
        for report in ({},{'final_files':[],'candidate_hashes':{}},None):
            with self.assertRaises(SafetyError):inspect_preservation(report,BASE)

    def test_cli_explicit_inputs_and_failed_preservation_exit(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root=Path(directory);baseline=root/'baseline.py';saved=root/'report.json'
            baseline.write_text(BASE,encoding='utf-8')
            source='    def test_broken(self): pass\n'
            saved.write_text(json.dumps({'schema_version':1,'run_id':'offline','status':'saved',
                'combined_diff':'','final_files':{'test_storage.py':source},
                'candidate_hashes':{'test_storage.py':hashlib.sha256(source.encode()).hexdigest()}}),encoding='utf-8')
            with patch('sys.stdout',new_callable=io.StringIO) as output:
                self.assertEqual(main([str(saved),'--baseline',str(baseline)]),2)
                self.assertEqual(json.loads(output.getvalue())['status'],'failed_preservation')


class ImplementationReviewTests(unittest.TestCase):
    def test_revision_plan_is_bound_to_candidate_and_not_an_edit_grant(self):
        from task_manager_preparation import plan_implementation_revision
        saved=self.saved('def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    return True\n')
        plan=plan_implementation_revision(saved)
        self.assertEqual(plan['status'],'proposed_for_human_review')
        self.assertEqual(plan['candidate_sha256'],saved['candidate_hashes']['storage.py'])
        self.assertEqual(plan['suggested_review_scope']['success_return_lines'],[3])
        self.assertEqual(plan['suggested_review_scope']['candidate_line_range'],[1,3])
        self.assertFalse(plan['generation_authorized'])
        self.assertFalse(plan['execution_authorized'])
        self.assertFalse(plan['source_application'])
        self.assertTrue(all(row['status']=='unverified' for row in plan['verification_obligations']))
        self.assertIn('missing-ID',plan['steps'][2])

    def test_revision_plan_missing_or_untrusted_evidence_is_unavailable(self):
        from task_manager_preparation import plan_implementation_revision
        saved=self.saved('pass\n');saved['candidate_hashes']['storage.py']='wrong'
        self.assertEqual(plan_implementation_revision(saved)['status'],'unavailable')
        self.assertEqual(plan_implementation_revision(None)['status'],'unavailable')

    def test_revision_plan_refuses_to_guess_other_repairs_or_claim_success(self):
        from task_manager_preparation import plan_implementation_revision
        for text in ('def complete_task(path, task_id): return True\n',
                     'def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    def unused(): return True\n',
                     'def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    if False: save_tasks(path, tasks)\n    return True\n'):
            plan=plan_implementation_revision(self.saved(text))
            self.assertEqual(plan['status'],'manual_review_required')
            self.assertEqual(plan['steps'],[])
            self.assertEqual(plan['functional_correctness'],'not_verified')

    def test_revision_plan_stops_minimal_save_advice_after_return_scope_regression(self):
        from task_manager_preparation import plan_implementation_revision
        before='def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    for task in tasks:\n        if task["id"]==task_id:\n            task["completed"]=True\n            return True\n    return False\n'
        saved=self.saved(before.replace('            return True','    return True'))
        saved['inspected_files']={'storage.py':before}
        plan=plan_implementation_revision(saved)
        self.assertEqual(plan['status'],'manual_review_required')
        self.assertEqual(plan['steps'],[])
        self.assertIn('Success-return scope',plan['review_reason'])
        self.assertFalse(plan['source_application'])

    def test_revision_plan_never_reads_sources_executes_or_mutates_report(self):
        import copy
        from task_manager_preparation import plan_implementation_revision
        saved=self.saved('raise RuntimeError("NEVER EXECUTE")\ndef complete_task(path, task_id):\n    tasks=load_tasks(path)\n    return True\n')
        saved['source_repository']='Z:/never-read'
        saved['revision_plan']={'source_application':True}
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No files')):
            plan=plan_implementation_revision(saved)
        self.assertEqual(saved,before)
        self.assertFalse(plan['source_application'])

    def test_followup_adds_feedback_without_expanding_scope_or_mutating_original(self):
        from task_manager_preparation import persistence_followup_request
        root=Path.cwd()/'workspace/task-manager-persistence-followup'
        original=implementation_request(root)
        followup=persistence_followup_request(root)
        self.assertTrue(followup['description'].startswith(original['description']))
        self.assertIn('omitted saving',followup['description'])
        self.assertEqual({k:v for k,v in followup.items() if k!='description'},
                         {k:v for k,v in original.items() if k!='description'})
        self.assertEqual(implementation_request(root),original)
        followup['authorized_files']['test_storage.py'].append('modify')
        self.assertEqual(persistence_followup_request(root)['authorized_files']['test_storage.py'],['read'])

    def saved(self, text):
        return {'final_files': {'storage.py': text},
                'candidate_hashes': {'storage.py': hashlib.sha256(text.encode()).hexdigest()},
                'request': {'authorized_files': {'storage.py': ['read', 'modify']}}}

    def review(self, text):
        from task_manager_preparation import inspect_implementation
        return inspect_implementation(self.saved(text))

    def test_missing_persistence_is_actionable(self):
        result=self.review('def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    return True\n')
        self.assertEqual(result['status'],'needs_revision')
        self.assertIn('persist the updated tasks before returning True',result['diagnostics'][0])
        self.assertEqual(result['implementation_correctness'],'not_verified')

    def test_save_observed_never_proves_correctness_or_control_flow(self):
        for body in ('    save_tasks(path, tasks)\n    return True\n',
                     '    if False: save_tasks(path, tasks)\n    return True\n'):
            result=self.review('def complete_task(path, task_id):\n    tasks=load_tasks(path)\n'+body)
            self.assertEqual(result['status'],'human_review_required')
            self.assertEqual(result['functional_execution'],'not_performed')
            self.assertFalse(result['application_authorized'])
            self.assertEqual(result['implementation_correctness'],'not_verified')

    def test_nested_or_wrong_argument_calls_do_not_satisfy_observation(self):
        for body in ('    def unused(): save_tasks(path, tasks)\n',
                     '    class Unused:\n        save_tasks(path, tasks)\n',
                     '    unused=lambda: save_tasks(path, tasks)\n',
                     '    save_tasks(other, tasks)\n', '    save_tasks(path, other)\n',
                     '    save_tasks(path=path, tasks=tasks)\n'):
            result=self.review('def complete_task(path, task_id):\n    tasks=load_tasks(path)\n'+body+'    return True\n')
            self.assertEqual(result['observations']['save_tasks_path_tasks_call_lines'],[])

    def test_missing_duplicate_nested_or_wrong_signature(self):
        for text in ('pass\n', 'def outer():\n    def complete_task(path, task_id): pass\n',
                     'def complete_task(path, task_id): pass\ndef complete_task(path, task_id): pass\n',
                     'async def complete_task(path, task_id): pass\n',
                     'def complete_task(path, task_id=None): pass\n'):
            self.assertEqual(self.review(text)['status'],'needs_revision')

    def test_hash_scope_parse_and_size_fail_closed(self):
        from task_manager_preparation import inspect_implementation
        saved=self.saved('def complete_task(path, task_id): pass\n')
        saved['candidate_hashes']['storage.py']='bad'
        self.assertEqual(inspect_implementation(saved)['status'],'unavailable')
        for value in (None,{}, {'final_files':[]}):
            self.assertEqual(inspect_implementation(value)['status'],'unavailable')
        saved=self.saved('pass');saved['request']['authorized_files']['storage.py']=['read']
        self.assertEqual(inspect_implementation(saved)['status'],'unavailable')
        self.assertEqual(self.review('def broken(')['status'],'unavailable')
        self.assertEqual(self.review('# large\n'*40000)['status'],'unavailable')

    def test_no_execution_file_access_or_report_mutation(self):
        import copy
        from task_manager_preparation import inspect_implementation
        saved=self.saved('raise RuntimeError("NEVER RUN")\n')
        saved['source_repository']='Z:/must-not-read'
        saved['implementation_correctness']='verified'
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No files')):
            result=inspect_implementation(saved)
        self.assertEqual(saved,before)
        self.assertEqual(result['implementation_correctness'],'not_verified')

    def test_implementation_cli_and_malformed_report(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            path=Path(directory)/'report.json'
            saved=self.saved('def complete_task(path, task_id):\n    return True\n')
            saved.update(schema_version=1,run_id='mock',status='saved',combined_diff='')
            path.write_text(json.dumps(saved),encoding='utf-8')
            with patch('sys.stdout',new_callable=io.StringIO) as output:
                self.assertEqual(main([str(path),'--implementation']),2)
                self.assertEqual(json.loads(output.getvalue())['status'],'needs_revision')
            path.write_text('{',encoding='utf-8')
            with patch('sys.stdout',new_callable=io.StringIO) as output:
                self.assertEqual(main([str(path),'--implementation']),2)
                self.assertFalse(json.loads(output.getvalue())['passed'])


if __name__=='__main__':unittest.main()
