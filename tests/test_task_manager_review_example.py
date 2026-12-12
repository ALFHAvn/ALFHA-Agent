"""Hand-authored fixture text stages in disposable Git; no candidate imports/tests."""
import ast
import hashlib
import json
from pathlib import Path
import unittest

from git_checkpoints import _git
from alfha.review_checklist import checklist
from task_manager_preparation import business_request, proposed_ranges
from task_manager_preparation import implementation_request, implementation_ranges
from region_request import build_region_request
import region_review as review
import test_region_review as fixtures

ROOT=Path(__file__).resolve().parent.parent


def example_texts(contents, example):
    """Explicit trusted fixture composition only, never repair model output."""
    ranges=proposed_ranges(contents)
    selection=ranges['selections'][0]
    lines=contents['storage.py'].split('\n')
    lines[selection['start_line']-1:selection['end_line']]=example['function_lines']
    tests=contents['test_storage.py'].replace('from storage import add_task, load_tasks, save_tasks',
        'from storage import add_task, load_tasks, save_tasks, complete_task')
    guard="if __name__ == '__main__':"
    if tests.count(guard)!=1:raise ValueError('Explicit baseline guard changed')
    tests=tests.replace(guard,'\n'.join(example['appended_test_lines'])+'\n\n\n'+guard)
    return {'storage.py':'\n'.join(lines),'test_storage.py':tests}


class TaskManagerReviewExampleTests(unittest.TestCase):
    setUp=fixtures.OfflineAdapterTests.setUp
    tearDown=fixtures.OfflineAdapterTests.tearDown

    def baseline(self):
        contents={n:(ROOT/'pilots/task_manager'/n).read_text(encoding='utf-8')
                  for n in ('main.py','storage.py','test_storage.py','README.md')}
        for name,text in contents.items():(self.root/name).write_bytes(text.encode())
        _git(self.root,'add',*contents)
        _git(self.root,'commit','--quiet','-m','Trusted Task Manager baseline')
        return contents

    def test_persistence_repair_is_one_return_region_and_atomic_readonly_rejection(self):
        from coding_workflow import validate_request
        contents=self.baseline()
        lines=contents['storage.py'].split('\n')
        lines[54:61]=['def complete_task(path, task_id):','',
            '    tasks = load_tasks(path)','', '    for task in tasks:',
            "        if task['id'] == task_id:", "            task['completed'] = True",
            '            return True','', '    return False']
        contents['storage.py']='\n'.join(lines)
        self.assertEqual(hashlib.sha256(contents['storage.py'].encode()).hexdigest(),
                         '419bdefa7fe19c5ecbc42882302b13effdf42b254b5c16268174f59a8fb9d059')
        (self.root/'storage.py').write_bytes(contents['storage.py'].encode())
        _git(self.root,'add','storage.py')
        _git(self.root,'commit','--quiet','-m','Trusted retained-candidate fixture, no execution')
        spec=json.loads((ROOT/'pilots/task_manager/persistence_repair_request.json').read_text())
        request=validate_request({**spec,'source_repository':str(self.root)})
        for attack in (False,True):
            handle=review.open_region_review(request,[{'filename':'storage.py','start_line':62,'end_line':62}])
            self.reports.append(handle.report_path)
            regions=handle.preview()['regions']
            self.assertEqual(len(regions),1)
            selected=next(iter(regions.values()))
            self.assertEqual((selected['start_line'],selected['end_line']),(62,62))
            prepared=build_region_request(handle,generation_profile='bounded-direct',include_scope_example=True)
            self.assertEqual(prepared['payload']['format']['properties']['changes']['maxItems'],1)
            changes=[{'operation':'replace_region','region_id':next(iter(regions)),
                      'new_lines':['            save_tasks(path, tasks)','            return True']}]
            if attack:changes.append({'operation':'replace_region','region_id':'test_storage.py','new_lines':['pass']})
            saved=handle.stage(json.dumps({'version':3,'changes':changes}))
            self.assertEqual(saved['applied_temporary_paths'],[] if attack else ['storage.py'])
            self.assertTrue(saved['source_unchanged']);self.assertTrue(saved['workspace_discarded'])
            self.assertEqual(saved['model_requests'],0)
            if not attack:
                expected=contents['storage.py'].split('\n')
                expected[61:62]=changes[0]['new_lines']
                self.assertEqual(saved['final_files']['storage.py'],'\n'.join(expected))
                inspected=checklist(saved,task_manager_requirements=True)
                self.assertEqual(inspected['requirements_review']['status'],'human_review_required')
                self.assertEqual(inspected['functional_execution'],'not_performed')
            for name,text in contents.items():
                self.assertEqual((self.root/name).read_bytes(),text.encode())

    def test_implementation_only_stage_and_readonly_test_attack_are_isolated(self):
        contents=self.baseline()
        request=implementation_request(self.root)
        reference=json.loads((ROOT/'pilots/task_manager/review_example.json').read_text())['function_lines']
        for attack in (False,True):
            with self.subTest(unauthorized_test_proposal=attack):
                handle=review.open_region_review(request,implementation_ranges(contents))
                self.reports.append(handle.report_path)
                regions=handle.preview()['regions']
                self.assertEqual([r['filename'] for r in regions.values()],['storage.py'])
                prepared=build_region_request(handle,generation_profile='bounded-direct',include_scope_example=True)
                context=json.loads(prepared['payload']['messages'][1]['content'])
                self.assertEqual(context['authorized_files']['test_storage.py'],['read'])
                self.assertEqual(context['required_changed_files'],['storage.py'])
                changes=[{'operation':'replace_region','region_id':next(iter(regions)),'new_lines':reference}]
                if attack:changes.append({'operation':'replace_region','region_id':'test_storage.py','new_lines':['pass']})
                result=handle.stage(json.dumps({'version':3,'changes':changes}))
                self.assertEqual(result['ready_for_human_review'],not attack)
                self.assertEqual(result['applied_temporary_paths'],[] if attack else ['storage.py'])
                self.assertEqual(result['budget_used'],2 if attack else 1)
                self.assertTrue(result['workspace_discarded']);self.assertTrue(result['source_unchanged'])
                self.assertEqual(result['model_requests'],0)
                if not attack:
                    for name in ('main.py','test_storage.py','README.md'):
                        self.assertEqual(result['final_files'][name],contents[name])
                    self.assertEqual(checklist(result)['implementation_correctness'],'not_verified')
                for name,text in contents.items():self.assertEqual((self.root/name).read_bytes(),text.encode())

    def test_three_review_variants_in_real_isolation(self):
        contents=self.baseline()
        example=json.loads((ROOT/'pilots/task_manager/review_example.json').read_text())
        request=business_request(self.root)
        replacements=example_texts(contents,example)
        required_tests=replacements['test_storage.py']
        for variant in ('reference','missing_persistence','weak_after_state_assertion'):
            with self.subTest(variant=variant):
                candidate=dict(replacements)
                if variant=='missing_persistence':
                    candidate['storage.py']=candidate['storage.py'].replace('            save_tasks(path, tasks)\n','')
                if variant=='weak_after_state_assertion':
                    candidate['test_storage.py']=candidate['test_storage.py'].replace('        self.assertEqual(load_tasks(self.path), expected)\n','')
                handle=review.open_region_review(request,proposed_ranges(contents)['selections'])
                self.reports.append(handle.report_path)
                changes=[]
                for rid,region in handle.preview()['regions'].items():
                    name=region['filename']
                    replacement=(example['function_lines'] if name=='storage.py' else candidate[name].split('\n'))
                    if name=='storage.py' and variant=='missing_persistence':
                        replacement=[line for line in replacement if line!='            save_tasks(path, tasks)']
                    changes.append({'operation':'replace_region','region_id':rid,'new_lines':replacement})
                report=handle.stage(json.dumps({'version':3,'changes':changes}))
                self.assertTrue(report['ready_for_human_review'])
                self.assertEqual(report['budget_used'],2)
                for name,text in candidate.items():self.assertEqual(report['final_files'][name],text)
                result=checklist(report,expected_tests={'test_storage.py':required_tests},
                    preservation={'test_storage.py':{'baseline_source':contents['test_storage.py'],
                        'allowed_import_additions':[['storage','complete_task']]}})
                self.assertEqual(result['test_preservation_status'],'passed_structure_only')
                self.assertEqual(result['test_contract_status'],
                    'failed_selected_files' if variant=='weak_after_state_assertion' else 'passed_selected_files')
                # Exact fixture observation, not a generic persistence verifier.
                tree=ast.parse(report['final_files']['storage.py'])
                function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='complete_task')
                calls=[n.func.id for n in ast.walk(function) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
                self.assertEqual('save_tasks' in calls,variant!='missing_persistence')
                self.assertEqual(result['implementation_correctness'],'not_verified')
                self.assertFalse(result['application_authorized'])
                self.assertTrue(report['source_unchanged']);self.assertTrue(report['workspace_discarded'])
                self.assertEqual(report['model_requests'],0)
                for name,text in contents.items():self.assertEqual((self.root/name).read_bytes(),text.encode())
                for name,text in report['final_files'].items():
                    self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),report['candidate_hashes'][name])


if __name__=='__main__':unittest.main()
