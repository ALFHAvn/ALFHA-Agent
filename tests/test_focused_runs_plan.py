"""Data-only frozen request checks; never model generation or candidate execution."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).parent.parent
def read(name):return json.loads((ROOT/'evaluations'/name).read_text(encoding='utf-8-sig'))


class FocusedRunsPlanTests(unittest.TestCase):
    def setUp(self):
        self.plan=read('focused_runs_coder_plan.json')
        self.original=next(c for c in read('coding_context_plan.json')['cells']
            if c['task']=='encode_runs' and c['presentation']=='function-focused-v1')

    def test_only_model_identity_changes_from_existing_function_request(self):
        expected=copy.deepcopy(self.original['template'])
        expected['normalized_payload']['model']='qwen2.5-coder:3b-instruct-q4_K_M'
        expected['expected_model_digest']='f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225'
        self.assertEqual(self.plan['template'],expected)
        self.assertEqual(self.plan['request'],self.original['request'])

    def test_exact_scope_and_no_execution_authority(self):
        self.assertEqual(self.plan['request']['authorized_files'],{'runs.py':['read','modify']})
        self.assertEqual(self.plan['request']['required_changed_files'],['runs.py'])
        self.assertEqual([(r['filename'],r['start_line'],r['end_line']) for r in self.plan['template']['regions']],
                         [('runs.py',4,6)])
        self.assertFalse(any(self.plan['authorization'].values()))
        self.assertEqual(self.plan['maximum_requests'],1)
        self.assertEqual(self.plan['retries'],0)
        self.assertEqual(self.plan['operation_budget'],6)
        self.assertFalse(self.plan['request']['validation_requirements']['docker_execution'])

    def test_limits_schema_and_source_derived_cards_remain_fixed(self):
        payload=self.plan['template']['normalized_payload']
        self.assertEqual(payload['options'],{'temperature':0,'num_ctx':8192,'num_predict':4096})
        self.assertIs(payload['think'],False)
        self.assertFalse(payload['stream'])
        self.assertEqual(self.plan['template']['http_timeout_seconds'],180)
        self.assertEqual(payload['format']['properties']['version']['const'],3)
        context=json.loads(payload['messages'][1]['content'])
        selected=next(iter(context['selected_regions'].values()))
        self.assertEqual(selected['declaration'],'def encode_runs(values):')
        self.assertEqual(context['task'],self.original['request']['description'])
        self.assertNotIn('vectors',context)
        self.assertNotIn('expected',context)

    def test_independent_acceptance_identity_and_unregistered_execution(self):
        path=ROOT/self.plan['acceptance_manifest']
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),self.plan['acceptance_manifest_sha256'])
        task=json.loads(path.read_bytes())['encode_runs']
        self.assertEqual(len(task['vectors']),6)
        self.assertEqual(task['extra_observations'],read('coding_context_acceptance.json')['encode_runs']['extra_observations'])
        self.assertIn('not implemented',task['worker_registration'])
        self.assertEqual(self.plan['template']['source_snapshot'],self.original['template']['source_snapshot'])


if __name__=='__main__':unittest.main()
