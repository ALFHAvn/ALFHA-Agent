"""Mocked latency controls, completion gates and offline metric accounting."""
from contextlib import nullcontext
import copy
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from httpx import ReadTimeout
from ollama import ChatResponse
from ollama._types import ChatRequest
import interactive_review as review
from alfha import review_generation as generation
from tests import test_coding_workflow as fixtures
from tests import test_interactive_review as review_fixtures
from evaluations.review_latency import summarize
from git_checkpoints import SafetyError, _source_snapshot


class GenerationSettingsTests(unittest.TestCase):
    def test_coder_plan_preserves_task_and_changes_only_model_identity(self):
        folder=Path(__file__).parent.parent/'evaluations'
        original=json.loads((folder/'focused_persistence_correction_plan.json').read_text(encoding='utf-8-sig'))
        proposed=json.loads((folder/'focused_persistence_coder_plan.json').read_text(encoding='utf-8-sig'))
        expected=copy.deepcopy(original['template'])
        expected['normalized_payload']['model']='qwen2.5-coder:3b-instruct-q4_K_M'
        expected['expected_model_digest']='f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225'
        self.assertEqual(proposed['template'],expected)
        for key in ('request','acceptance_sha256','operation_budget','authorization',
                    'maximum_requests','retries','generation_profile'):
            self.assertEqual(proposed[key],original[key])
        self.assertFalse(any(proposed['authorization'].values()))

    def test_region_token_exhaustion_precedes_empty_content_diagnostic(self):
        from alfha.region_response import RegionResponseError, validate_region_response
        raw = {'model':'qwen3:4b', 'done':True, 'done_reason':'length', 'eval_count':4096,
               'message':{'role':'assistant', 'content':'', 'thinking':'Unfinished reasoning'}}
        with self.assertRaises(RegionResponseError) as caught:
            validate_region_response(raw, model='qwen3:4b', generation_profile='bounded-thinking')
        self.assertEqual(caught.exception.domain, 'completion_verification')
        self.assertIn('token limit', str(caught.exception))
        self.assertEqual(caught.exception.raw, raw)
        raw['done_reason'] = 'stop'
        with self.assertRaises(RegionResponseError) as caught:
            validate_region_response(raw, model='qwen3:4b', generation_profile='bounded-thinking')
        self.assertEqual(caught.exception.domain, 'response_schema')

    def test_thinking_plan_changes_only_requested_thinking_in_payload(self):
        folder = Path(__file__).parent.parent / 'evaluations'
        original = json.loads((folder / 'focused_persistence_correction_plan.json').read_text(encoding='utf-8-sig'))
        proposed = json.loads((folder / 'focused_persistence_thinking_plan.json').read_text(encoding='utf-8-sig'))
        expected = copy.deepcopy(original['template'])
        expected['normalized_payload']['think'] = True
        self.assertEqual(proposed['template'], expected)
        for key in ('request', 'acceptance_sha256', 'operation_budget', 'authorization',
                    'model', 'maximum_requests', 'retries'):
            self.assertEqual(proposed[key], original[key])
        self.assertFalse(any(proposed['authorization'].values()))

    def test_bounded_thinking_is_explicit_with_same_limits(self):
        direct = generation.settings('bounded-direct')
        thinking = generation.settings('bounded-thinking')
        self.assertIs(thinking['think'], True)
        self.assertEqual(thinking['options'], direct['options'])
        self.assertEqual(generation.TIMEOUT_SECONDS, 180)
        serialized = ChatRequest(model='qwen3:4b', **thinking).model_dump(exclude_none=True)
        self.assertIs(serialized['think'], True)
        response = {'done': True, 'done_reason': 'stop', 'eval_count': 4096,
                    'message': {'thinking': 'Reasoning metadata', 'content': '{}'}}
        self.assertIsNone(generation.completion_problem(response, 'bounded-thinking'))
        for count in (None, True, -1, 4097):
            response['eval_count'] = count
            self.assertIsNotNone(generation.completion_problem(response, 'bounded-thinking'))
        self.assertIsNotNone(generation.completion_problem({}, 'bounded-thinking'))

    def test_standard_is_unchanged_and_bounded_profile_is_explicit(self):
        self.assertEqual(generation.settings(), {'options':{'temperature':0,'num_ctx':8192}})
        bounded = generation.settings('bounded-direct')
        self.assertEqual(bounded, {'think':False,'options':{'temperature':0,'num_ctx':8192,'num_predict':4096}})
        serialized = ChatRequest(model='qwen3:4b', **bounded).model_dump(exclude_none=True)
        self.assertIs(serialized['think'], False)
        self.assertEqual(serialized['options']['num_predict'],4096)
        bounded['options']['num_predict']=1
        self.assertEqual(generation.settings('bounded-direct')['options']['num_predict'],4096)
        for value in ('other',None,{},False):
            with self.assertRaises(SafetyError): generation.settings(value)

    def test_complete_json_cannot_override_length_stop(self):
        for profile in generation.PROFILES:
            self.assertIn('token limit',generation.completion_problem({'done':True,'done_reason':'length'},profile))
            self.assertIsNotNone(generation.completion_problem({'done':False,'done_reason':'stop'},profile))
        self.assertIsNone(generation.completion_problem({},'standard'))
        self.assertIsNotNone(generation.completion_problem({},'bounded-direct'))
        self.assertIsNotNone(generation.completion_problem({'done':True,'done_reason':'stop',
            'message':{'thinking':'not honored'}},'bounded-direct'))
        for count in (None,True,-1,4097):
            self.assertIsNotNone(generation.completion_problem({'done':True,'done_reason':'stop',
                'eval_count':count},'bounded-direct'))
        self.assertIsNone(generation.completion_problem({'done':True,'done_reason':'stop',
            'eval_count':100},'bounded-direct'))

    def test_metrics_distinguish_characters_tokens_and_missing_evidence(self):
        metrics=generation.response_metrics({'eval_count':120,'eval_duration':2_000_000_000,
            'load_duration':1_000_000_000,'message':{'thinking':'abc','content':'{}'}})
        self.assertEqual(metrics['generated_tokens_per_second'],60)
        self.assertEqual(metrics['thinking_characters'],3)
        self.assertIsNone(metrics['thinking_tokens'])
        self.assertIsNone(metrics['prompt_eval_count'])
        for value in (-1,True,float('nan'),float('inf')):
            self.assertIsNone(generation.response_metrics({'eval_count':value})['eval_count'])
        report={'review':{'payload':{'options':{}},'response_seconds':180,'errors':['ReadTimeout']}}
        row=summarize(report,'saved')[0]
        self.assertFalse(row['response_available']);self.assertIsNone(row['response'])
        self.assertIsNone(row['request']['output_token_limit'])
        self.assertIsNone(row['request']['tokenizer_count'])

    def test_cli_bounded_is_opt_in_and_does_not_route_legacy(self):
        import main
        with patch.object(main,'main',side_effect=AssertionError('No legacy')), \
             patch.object(review,'main',return_value=0) as route:
            self.assertEqual(main.cli(['--review-bounded']),0)
            route.assert_called_once_with(generation_profile='bounded-direct')
        with patch.object(review,'main',side_effect=AssertionError('No generation')):
            self.assertEqual(main.cli(['--review-bounded','--apply']),2)


class GenerationReviewTests(unittest.TestCase):
    setUp=fixtures.WorkflowTests.setUp
    tearDown=fixtures.WorkflowTests.tearDown
    request=fixtures.WorkflowTests.request

    def run_response(self, response, profile='bounded-direct'):
        before=_source_snapshot(self.root);calls=[]
        def chat(**payload):
            calls.append(copy.deepcopy(payload))
            if isinstance(response,BaseException): raise response
            return response
        with patch.object(review,'workload_guard',side_effect=lambda _:nullcontext()), \
             patch.object(review,'check_readiness',return_value={'ready':True,'errors':[]}), \
             patch.object(review,'check_dependencies',return_value={'ready':True}), \
             patch.object(review,'Client',side_effect=AssertionError('No live model')):
            result=review.run_review(self.request(),chat_fn=chat,generation_profile=profile)
        self.reports.append(Path(result['report_path']))
        self.assertEqual(before,_source_snapshot(self.root))
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual(len(calls),1)
        self.assertEqual(json.loads(self.reports[-1].read_bytes()),result)
        return result,calls

    def response(self, **metadata):
        response=review_fixtures.reply(review_fixtures.line(),review_fixtures.line('b.py',['B = 2',''],['B = 3','']))
        return ChatResponse(**{**response.model_dump(), **metadata})

    def test_bounded_complete_response_preserves_edit_and_safety_workflow(self):
        result,calls=self.run_response(self.response(done=True,done_reason='stop',eval_count=123,eval_duration=1_000_000_000))
        self.assertTrue(result['ready_for_human_review'])
        self.assertFalse(calls[0]['think'])
        self.assertEqual(calls[0]['options']['num_predict'],4096)
        self.assertEqual(result['budget_used'],2)
        self.assertEqual(result['response_metrics']['eval_count'],123)
        self.assertEqual(result['timeout_seconds'],180)

    def test_explicit_thinking_metadata_never_becomes_proposal_content(self):
        response = self.response(done=True, done_reason='stop', eval_count=300)
        response.message.thinking = 'Untrusted reasoning, not an edit document'
        result, calls = self.run_response(response, 'bounded-thinking')
        self.assertIs(calls[0]['think'], True)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['budget_used'], 2)
        self.assertEqual(result['response_metrics']['thinking_characters'], len(response.message.thinking))

    def test_thinking_with_no_final_proposal_cannot_stage(self):
        response = ChatResponse(done=True, done_reason='stop', eval_count=4096,
            message={'role':'assistant', 'content':'', 'thinking':'No final proposal'})
        with patch.object(review, 'run_proposals', side_effect=AssertionError('No staging')):
            result, _ = self.run_response(response, 'bounded-thinking')
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['accepted_changes'], [])

    def test_truncated_even_valid_json_never_stages_and_does_not_retry(self):
        for profile in generation.PROFILES:
            with patch.object(review,'run_proposals',side_effect=AssertionError('No staging')):
                result,_=self.run_response(self.response(done=True,done_reason='length'),profile)
            self.assertEqual(result['failure_domain'],'generation_incomplete')
            self.assertEqual(result['accepted_changes'],[])
            self.assertEqual(result['budget_used'],0)
            self.assertIn('raw_response',result)

    def test_missing_completion_and_ignored_thinking_control_rejected(self):
        for response in (self.response(),self.response(done=False),
                         ChatResponse(done=True,done_reason='stop',message={
                             'role':'assistant','content':'{}','thinking':'unexpected'})):
            with patch.object(review,'run_proposals',side_effect=AssertionError('No staging')):
                result,_=self.run_response(response)
            self.assertEqual(result['failure_domain'],'generation_incomplete')
            self.assertFalse(result['ready_for_human_review'])

    def test_timeout_has_no_invented_metrics_or_cancellation_claim(self):
        result,_=self.run_response(ReadTimeout('controlled timeout'))
        self.assertEqual(result['failure_domain'],'generation_transport_timeout')
        self.assertNotIn('response_metrics',result)
        self.assertNotIn('staging',result)
        self.assertFalse(result['server_cancellation_verified'])
        self.assertEqual(result['model_requests'],1)
        self.assertEqual(result['budget_used'],0)

    def test_bounded_malformed_or_native_responses_never_stage(self):
        bodies = ['not json', '```json\n{}\n```', '{"version":2,"changes":[',
                  '{"version":1,"changes":[]}',
                  '{"version":2,"changes":[{"operation":"replace_lines","filename":"../outside.py",'
                  '"old_lines":["x"],"new_lines":["y"]}]}']
        for content in bodies:
            response = ChatResponse(done=True,done_reason='stop',eval_count=100,
                                    message={'role':'assistant','content':content})
            result,_ = self.run_response(response)
            self.assertEqual(result['accepted_changes'],[])
            self.assertFalse(result['ready_for_human_review'])
        response = ChatResponse(done=True,done_reason='stop',eval_count=100,
            message={'role':'assistant','content':'{}', 'tool_calls':[
                {'function':{'name':'write_file','arguments':{'filename':'outside.py'}}}]})
        result,_ = self.run_response(response)
        self.assertNotIn('staging',result)
        self.assertFalse(result['ready_for_human_review'])

    def test_invalid_profile_stops_before_any_work(self):
        with patch.object(review,'check_readiness',side_effect=AssertionError('No work')):
            with self.assertRaises(SafetyError):
                review.run_review(self.request(),generation_profile='unlimited')

    def test_owned_client_closes_on_success_timeout_and_interrupt(self):
        for outcome in (self.response(done=True,done_reason='stop',eval_count=100),
                        ReadTimeout('controlled timeout'), KeyboardInterrupt()):
            with patch.object(review,'workload_guard',side_effect=lambda _:nullcontext()), \
                 patch.object(review,'check_readiness',return_value={'ready':True,'errors':[]}), \
                 patch.object(review,'check_dependencies',return_value={'ready':True}), \
                 patch.object(review,'Client') as client:
                if isinstance(outcome,BaseException):
                    client.return_value.chat.side_effect=outcome
                else:
                    client.return_value.chat.return_value=outcome
                before=_source_snapshot(self.root)
                result=review.run_review(self.request(),generation_profile='bounded-direct')
                self.reports.append(Path(result['report_path']))
                client.return_value.close.assert_called_once_with()
                client.return_value.chat.assert_called_once()
                self.assertEqual(before,_source_snapshot(self.root))
                self.assertTrue(result['workspace_discarded'])

    def test_offline_bounded_plan_retains_fixed_task_and_permissions(self):
        import prepare_review_pilot as pilot
        real_mkdtemp=tempfile.mkdtemp
        with patch.object(pilot.tempfile,'mkdtemp',
                          side_effect=lambda **kw:real_mkdtemp(dir=self.root,**kw)), \
             patch.object(review,'Client',side_effect=AssertionError('No model')):
            _,plan=pilot.prepare(generation_profile='bounded-direct')
        self.assertFalse(plan['generation_authorized'])
        self.assertFalse(plan['candidate_execution_authorized'])
        self.assertFalse(plan['payload']['think'])
        self.assertEqual(plan['payload']['options']['num_predict'],4096)
        self.assertEqual(plan['request']['description'],pilot.DESCRIPTION)
        self.assertEqual(plan['request']['authorized_files']['README.md'],['read'])
        self.assertTrue(plan['inspection_discarded'])

    def test_comparison_is_offline_identical_except_generation_settings(self):
        import prepare_review_pilot as pilot
        real_mkdtemp=tempfile.mkdtemp
        with patch.object(pilot.tempfile,'mkdtemp',
                          side_effect=lambda **kw:real_mkdtemp(dir=self.root,**kw)), \
             patch.object(review,'Client',side_effect=AssertionError('No model')):
            output,plan=pilot.prepare_comparison()
        self.assertEqual(json.loads(output.read_bytes()),plan)
        self.assertFalse(plan['generation_authorized'])
        self.assertEqual(plan['maximum_model_requests'],2)
        self.assertEqual(plan['operation_budget_per_attempt'],6)
        bounded,standard=[copy.deepcopy(row['payload']) for row in plan['attempts']]
        self.assertIs(bounded.pop('think'),False)
        self.assertEqual(bounded['options'].pop('num_predict'),4096)
        self.assertEqual(bounded,standard)
        self.assertIn('transport_error',plan['stop_on'])
        self.assertEqual(plan['request']['description'],pilot.DESCRIPTION)
