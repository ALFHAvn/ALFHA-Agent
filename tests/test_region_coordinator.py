"""Mock response dictionaries only, actual disposable Git staging. No model calls."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
import json
import unittest
from unittest.mock import patch

from git_checkpoints import SafetyError, _source_snapshot
from alfha import region_coordinator as coordinator
import region_review as review
import test_region_review as fixtures


class MockCoordinatorTests(unittest.TestCase):
    tearDown = fixtures.OfflineAdapterTests.tearDown
    request = fixtures.OfflineAdapterTests.request
    open = fixtures.OfflineAdapterTests.open
    document = fixtures.OfflineAdapterTests.document

    def setUp(self):
        fixtures.OfflineAdapterTests.setUp(self)
        for name, fn in (('workload_guard',lambda _:nullcontext()),
                         ('check_readiness',lambda _:{'ready':True,'errors':[]})):
            mocked = patch.object(coordinator,name,side_effect=fn)
            mocked.start();self.addCleanup(mocked.stop)

    def job(self, profile='bounded-direct'):
        handle=self.open()
        job=coordinator.prepare_mock_coordinator(handle,generation_profile=profile)
        response={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
            'message':{'role':'assistant','content':json.dumps(self.document(handle))}}
        return handle,job,response

    def run_job(self,job,response,**kwargs):
        digest=kwargs.pop('digest',None)
        if digest is None: digest=job.view()['payload_sha256']
        return job.run(response,expected_payload_sha256=digest,
            mocked_dependencies=kwargs.pop('dependencies',{'mocked':True,'ready':True,'model':'qwen3:4b'}),**kwargs)

    def test_complete_mock_stages_without_model_or_authority(self):
        handle,job,response=self.job();before=_source_snapshot(self.root)
        with patch('ollama.Client',side_effect=AssertionError('No client')):
            result=self.run_job(job,response)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['model_requests'],0)
        self.assertEqual(result['mock_attempts'],1)
        self.assertEqual(result['mock_responses_consumed'],1)
        self.assertTrue(result['session_expired'])
        self.assertFalse(result['live_generation_authorized'])
        self.assertFalse(result['transport_instantiated'])
        self.assertIsNone(result['model_response_seconds'])
        self.assertEqual(handle.report()['model_requests'],0)
        self.assertEqual(handle.report()['mock_coordination'],result)
        self.assertEqual(before,_source_snapshot(self.root))
        with self.assertRaises(SafetyError):self.run_job(job,response)

    def test_digest_and_dependency_failures_precede_response_processing(self):
        for kwargs,domain in (({'digest':'changed'},'request_identity'),
                              ({'dependencies':{'ready':True}},'dependency_fixture')):
            handle,job,response=self.job();result=self.run_job(job,response,**kwargs)
            self.assertEqual(result['failure_domain'],domain)
            self.assertEqual(result['mock_responses_consumed'],0)
            self.assertEqual(handle.report()['applied_temporary_paths'],[])
            self.assertTrue(handle.report()['consumed'])

    def test_source_changes_fail_before_response_and_preserve_user_data(self):
        handle,job,response=self.job();(self.root/'note.txt').write_text('Keep')
        result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'infrastructure_source')
        self.assertEqual(result['mock_attempts'],0)
        self.assertEqual((self.root/'note.txt').read_text(),'Keep')
        self.assertEqual(handle.report()['applied_temporary_paths'],[])

    def test_readiness_failure_consumes_without_response_or_staging(self):
        handle,job,response=self.job()
        with patch.object(coordinator,'check_readiness',return_value={'ready':False}):
            result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'infrastructure_resource')
        self.assertEqual(result['mock_responses_consumed'],0)
        self.assertTrue(result['session_expired'])
        self.assertTrue(handle.report()['consumed'])

    def test_missing_or_incomplete_completion_never_stages(self):
        cases=({'done':False},{'done_reason':None},{'done_reason':'length'}, {'eval_count':4097})
        for changes in cases:
            handle,job,response=self.job();response.update(changes)
            result=self.run_job(job,response)
            self.assertEqual(result['failure_domain'],'completion_verification')
            self.assertEqual(handle.report()['applied_temporary_paths'],[])
        handle,job,response=self.job();response['message']['thinking']='not honored'
        self.assertEqual(self.run_job(job,response)['failure_domain'],'completion_verification')
        handle,job,response=self.job('standard');response.pop('done_reason')
        self.assertEqual(self.run_job(job,response)['failure_domain'],'completion_verification')

    def test_native_malformed_or_oversize_output_never_stages(self):
        for mode in ('native','malformed','oversize'):
            handle,job,response=self.job()
            if mode=='native':response['message']['tool_calls']=[{'function':{'name':'write_file'}}]
            if mode=='malformed':response['message']['content']='{'
            if mode=='oversize':response['message']['content']='x'*65537
            result=self.run_job(job,response)
            self.assertFalse(result['ready_for_human_review'])
            self.assertEqual(handle.report()['applied_temporary_paths'],[])

    def test_callable_or_wrong_model_response_not_accepted(self):
        handle,job,response=self.job()
        result=self.run_job(job,lambda: self.fail('Must never invoke supplied code'))
        self.assertEqual(result['failure_domain'],'response_schema')
        handle,job,response=self.job();response['model']='other:model'
        self.assertEqual(self.run_job(job,response)['failure_domain'],'response_schema')

    def test_timeout_interrupt_and_transport_failure_are_explicit_fixtures(self):
        for failure in ('timeout','interrupted','transport_error'):
            handle,job,_=self.job();result=self.run_job(job,None,mock_failure=failure)
            self.assertEqual(result['simulated_failure'],failure)
            self.assertEqual(result['model_requests'],0)
            self.assertEqual(result['mock_responses_consumed'],0)
            self.assertFalse(result['transport_instantiated'])
            self.assertTrue(handle.report()['consumed'])

    def test_invalid_region_proposal_preserves_atomic_rejection(self):
        handle,job,response=self.job();doc=json.loads(response['message']['content'])
        doc['changes'][1]['region_id']='invented';response['message']['content']=json.dumps(doc)
        result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'staging_or_static_validation')
        self.assertEqual(handle.report()['budget_used'],2)
        self.assertEqual(handle.report()['applied_temporary_paths'],[])
        self.assertTrue(handle.report()['workspace_discarded'])

    def test_guard_is_released_before_adapter_guard(self):
        handle,job,response=self.job();active=[]
        @contextmanager
        def guard(kind):
            self.assertFalse(active,'Guards must not nest')
            active.append(kind)
            try:yield
            finally:active.pop()
        with patch.object(coordinator,'workload_guard',side_effect=guard),patch.object(review,'workload_guard',side_effect=guard):
            result=self.run_job(job,response)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(active,[])

    def test_handoff_resource_and_source_changes_fail_closed(self):
        handle,job,response=self.job()
        with patch.object(review,'check_readiness',return_value={'ready':False}):
            result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'infrastructure_resource')
        handle,job,response=self.job()
        @contextmanager
        def changing_guard(_):
            yield
            (self.root/'handoff.txt').write_text('Keep handoff change')
        with patch.object(coordinator,'workload_guard',side_effect=changing_guard):
            result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'staging_safety')
        self.assertEqual(handle.report()['applied_temporary_paths'],[])
        self.assertEqual((self.root/'handoff.txt').read_text(),'Keep handoff change')

    def test_checkpoint_failure_propagates_and_consumes_session(self):
        handle,job,response=self.job();digest=job.view()['payload_sha256']
        with patch.object(review,'atomic_write',side_effect=OSError('Controlled persistence failure')):
            with self.assertRaises(OSError):self.run_job(job,response,digest=digest)
        self.assertEqual(job.report()['failure_domain'],'checkpoint_persistence')
        self.assertTrue(job.report()['session_expired'])
        self.assertTrue(handle.report()['consumed'])
        with self.assertRaises(SafetyError):self.run_job(job,response,digest=digest)

    def test_saved_data_and_concurrent_runs_cannot_replay(self):
        handle,job,response=self.job();prepared=job.view();prepared['payload']['messages'].clear()
        self.assertTrue(job.view()['payload']['messages'])
        with self.assertRaises(SafetyError):coordinator.prepare_mock_coordinator(handle.report(),generation_profile='bounded-direct')
        digest=job.view()['payload_sha256']
        def attempt(_):
            try:return self.run_job(job,response,digest=digest)
            except SafetyError:return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(value is not None for value in pool.map(attempt,range(2))),1)
        self.assertTrue(job.report()['session_expired'])

    def test_invalid_unicode_fixture_rejected_before_retention(self):
        handle,job,response=self.job();response['message']['content']='\ud800'
        result=self.run_job(job,response)
        self.assertEqual(result['failure_domain'],'response_schema')
        self.assertNotIn('raw_mock_response',result)
        self.assertFalse(result['ready_for_human_review'])
        self.assertTrue(handle.report()['consumed'])

    def test_actual_interruption_during_preflight_consumes_and_cancels(self):
        handle,job,response=self.job()
        with patch.object(coordinator,'_observe',side_effect=KeyboardInterrupt()):
            result=self.run_job(job,response)
        self.assertEqual(result['status'],'interrupted')
        self.assertEqual(result['mock_attempts'],0)
        self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['session_expired'])
        self.assertTrue(handle.report()['consumed'])


if __name__=='__main__':unittest.main()
