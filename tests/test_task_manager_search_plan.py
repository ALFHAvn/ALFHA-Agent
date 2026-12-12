"""Frozen task and independent acceptance sanity checks; no candidate execution."""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).parent.parent
def load(path):return json.loads((ROOT/path).read_bytes())
def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


class SearchPlanTests(unittest.TestCase):
    def setUp(self):
        self.plan=load('evaluations/task_manager_search_plan.json')
        self.task=load(self.plan['task_path'])
        self.acceptance=load(self.plan['acceptance_path'])

    def test_task_identity_and_exact_permission_scope(self):
        self.assertEqual(digest(self.plan['task_path']),self.plan['task_sha256'])
        self.assertEqual(self.task['request'],self.plan['request'])
        self.assertEqual(set(self.task),{'request','selections'})
        self.assertEqual(self.task['request']['authorized_files'],{'main.py':['read','modify'],'storage.py':['read']})
        self.assertEqual(self.task['request']['required_changed_files'],['main.py'])
        self.assertEqual(self.task['selections'],[{'filename':'main.py','start_line':8,'end_line':36}])
        self.assertEqual(self.task['request']['validation_requirements'],{'static':True,'docker_execution':False})
        # Historical consumed plan remains bound to its original command bytes.
        self.assertEqual(self.plan['command_source_sha256'],'c30ce6c67498a9584eb4c951b1dc2710abd18c6fa6a54f02680999aa04904605')

    def test_clean_copy_provenance_preserves_exact_effective_baseline(self):
        self.assertTrue(self.plan['request']['source_repository'].replace('\\','/').endswith('/workspace/task-manager-search-pilot'))
        self.assertEqual(self.plan['source_snapshot'],self.plan['template']['source_snapshot'])
        self.assertEqual(self.plan['template']['file_hashes'],{
            'main.py':'7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1',
            'storage.py':'0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02'})
        self.assertEqual(self.plan['baseline_provenance']['copied_sha256']['main.py'],self.plan['template']['file_hashes']['main.py'])
        self.assertIn('original dirty state/history unchanged',self.plan['baseline_provenance']['rule'])

    def test_model_settings_current_confirmation_and_no_hidden_answers(self):
        self.assertFalse(any(self.plan['authorization'].values()))
        self.assertEqual(self.plan['maximum_requests'],1)
        self.assertEqual(self.plan['retries'],0)
        self.assertEqual(self.plan['operation_budget'],6)
        payload=self.plan['template']['normalized_payload']
        self.assertEqual(payload['model'],'qwen2.5-coder:3b-instruct-q4_K_M')
        self.assertEqual(payload['options'],{'temperature':0,'num_ctx':8192,'num_predict':4096})
        self.assertFalse(payload['think'])
        self.assertEqual(self.plan['template']['http_timeout_seconds'],180)
        context=json.loads(payload['messages'][1]['content'])
        self.assertEqual(set(context['initial_file_lines']),{'main.py','storage.py'})
        self.assertNotIn('expected_stdout',context)
        self.assertNotIn('new_cases',context)
        self.assertEqual(next(iter(context['selected_regions'].values()))['declaration'],'def main(argv=None):')

    def test_independent_search_cases_and_original_regressions_are_fixed(self):
        self.assertEqual(digest(self.plan['acceptance_path']),self.plan['acceptance_sha256'])
        rows=self.acceptance['new_cases'];by_id={row['id']:row for row in rows}
        self.assertEqual(len(rows),9);self.assertEqual(len(by_id),9)
        self.assertFalse(self.acceptance['functional_execution_authorized'])
        self.assertEqual(digest(self.acceptance['existing_pending_cases_path']),self.acceptance['existing_pending_cases_sha256'])
        old=load(self.acceptance['existing_pending_cases_path'])
        self.assertEqual(len(old),8);self.assertEqual(sum(len(c['calls']) for c in old),9)
        self.assertEqual(by_id['search_and_pending']['expected_stdout'],'[ ] b  Alpha plan \n')
        self.assertEqual(by_id['query_spaces_are_literal']['expected_stdout'],'[ ] b  Alpha plan \n')
        self.assertNotIn('alpha Other',by_id['mixed_case_title_only']['expected_stdout'])
        self.assertEqual(by_id['invalid_shape']['expected_return_code'],2)
        self.assertIsNone(by_id['absent_storage']['initial_storage_utf8'])
        self.assertTrue(all(row['require_unchanged_bytes'] for row in rows if row['oracle']=='fixed_output'))

    def test_add_oracle_checks_output_id_and_preserved_existing_data(self):
        add=self.acceptance['new_cases'][-1]
        self.assertEqual(add['oracle'],'add_consistent_uuid')
        self.assertEqual(add['expected_existing_tasks'],json.loads(add['initial_storage_utf8']))
        self.assertEqual(add['expected_appended_fields'],{'title':'New task','completed':False})
        self.assertEqual(re.fullmatch(add['stdout_pattern'],'Added: '+'a'*32+'\n').group(1),'a'*32)
        self.assertIsNone(re.fullmatch(add['stdout_pattern'],'Added: '+'a'*32+'\\n'))
        self.assertIsNone(re.fullmatch(add['stdout_pattern'],'Added: invalid\n'))

    def test_fresh_review_changes_only_command_display_identity_not_task_scope(self):
        fresh=load('evaluations/task_manager_search_fresh_plan.json')
        for key in ('request','template','source_snapshot','task_sha256','acceptance_sha256',
                    'model','operation_budget','authorization','maximum_requests','retries'):
            self.assertEqual(fresh[key],self.plan[key])
        self.assertEqual(fresh['previous_invocation']['model_requests'],0)
        self.assertTrue(fresh['previous_invocation']['authorization_expired'])
        self.assertEqual(fresh['previous_plan_sha256'],digest('evaluations/task_manager_search_plan.json'))
        self.assertRegex(fresh['command_source_sha256'],r'^[0-9a-f]{64}$')
        self.assertNotEqual(fresh['command_source_sha256'],self.plan['command_source_sha256'])


if __name__=='__main__':unittest.main()
