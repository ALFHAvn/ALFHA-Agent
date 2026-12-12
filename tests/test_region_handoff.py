"""Mock approval + installed SDK mock HTTP; proposed Python never executes."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager,nullcontext
import json
import unittest
from unittest.mock import patch

import httpx
import ollama

from git_checkpoints import SafetyError,_source_snapshot
from alfha import region_coordinator as coordinator
from alfha import region_handoff as handoff
import region_review as review
import region_transport as transport
from tests.test_region_transport import prepared as transport_fixture
import test_region_review as fixtures


class MockGrantTests(unittest.TestCase):
    def setUp(self):
        self.now=0.0;self.handle=object();self.prepared={'payload_sha256':'payload','manifest_sha256':'manifest'}

    def grant(self):
        return transport._make_mock_grant(self.handle,self.prepared,lambda:self.now)

    def test_claim_then_exactly_one_dispatch(self):
        grant=self.grant();grant.claim(self.handle,self.prepared);grant.dispatch('payload')
        with self.assertRaises(SafetyError):grant.dispatch('payload')
        self.assertTrue(grant.report()['dispatched'])
        self.assertFalse(grant.report()['live_generation_authorized'])

    def test_expiry_clock_reversal_and_explicit_expire(self):
        for now in (60.0,61.0,-1.0,float('nan')):
            self.now=0.0;grant=self.grant();self.now=now
            with self.assertRaises(SafetyError):grant.claim(self.handle,self.prepared)
            self.assertTrue(grant.report()['expired'])
        self.now=0.0;grant=self.grant();grant.expire()
        with self.assertRaises(SafetyError):grant.claim(self.handle,self.prepared)

    def test_wrong_handle_manifest_or_digest_consumes(self):
        for owner,prepared in ((object(),self.prepared),(self.handle,{**self.prepared,'manifest_sha256':'wrong'}),
                               (self.handle,{**self.prepared,'payload_sha256':'wrong'})):
            grant=self.grant()
            with self.assertRaises(SafetyError):grant.claim(owner,prepared)
            with self.assertRaises(SafetyError):grant.claim(self.handle,self.prepared)

    def test_concurrent_claim_only_one_succeeds(self):
        grant=self.grant()
        def claim(_):
            try:grant.claim(self.handle,self.prepared);return True
            except SafetyError:return False
        with ThreadPoolExecutor(max_workers=2) as pool:self.assertEqual(sum(pool.map(claim,range(2))),1)

    def test_grant_never_enables_native_network_and_saved_data_rejected(self):
        data=transport_fixture();grant=transport._make_mock_grant(self.handle,data|{'manifest_sha256':'x'},lambda:0.0)
        grant.claim(self.handle,data|{'manifest_sha256':'x'})
        wrapper=transport.RegionLoopbackTransport()
        with patch.object(transport,'Client',side_effect=AssertionError('No native client')):
            with self.assertRaises(SafetyError):wrapper.send_once(data,expected_payload_sha256=data['payload_sha256'],mock_grant=grant)
        self.assertTrue(grant.report()['expired'])
        with self.assertRaises(SafetyError):transport._MockDispatchGrant(None,self.handle,self.prepared,lambda:0)


class MockHandoffTests(unittest.TestCase):
    tearDown=fixtures.OfflineAdapterTests.tearDown
    request=fixtures.OfflineAdapterTests.request
    open=fixtures.OfflineAdapterTests.open
    document=fixtures.OfflineAdapterTests.document

    def setUp(self):
        fixtures.OfflineAdapterTests.setUp(self)
        self.now=0.0
        for module in (handoff,coordinator):
            for name,fn in (('workload_guard',lambda _:nullcontext()),
                            ('check_readiness',lambda _:{'ready':True,'errors':[]})):
                mocked=patch.object(module,name,side_effect=fn);mocked.start();self.addCleanup(mocked.stop)

    def make(self,handler=None):
        handle=self.open();self.calls=[]
        def respond(request):
            self.calls.append(request)
            if handler is not None:return handler(request)
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
                'message':{'role':'assistant','content':json.dumps(self.document(handle))}})
        job=handoff.MockApprovalHandoff(handle,generation_profile='bounded-direct',
            mock_http=httpx.MockTransport(respond),clock=lambda:self.now)
        return handle,job

    def run_job(self,job,answer=None,dependencies=None):
        if answer is None:answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        return job.prompt(mocked_dependencies=dependencies if dependencies is not None else
            {'mocked':True,'ready':True,'model':'qwen3:4b'},input_fn=lambda _:answer,emit=lambda _:None)

    def test_confirmed_mock_handoff_stages_two_files_and_expires(self):
        before=_source_snapshot(self.root);handle,job=self.make();result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(len(self.calls),1)
        self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['mock_grant']['dispatched'])
        self.assertTrue(result['mock_grant']['expired'])
        self.assertTrue(result['session_expired'])
        self.assertTrue(result['transport']['client_close_completed'])
        self.assertFalse(result['live_generation_authorized'])
        self.assertEqual(handle.report()['mock_approval_handoff'],result)
        self.assertEqual(before,_source_snapshot(self.root))
        with self.assertRaises(SafetyError):self.run_job(job,answer='cancel')

    def test_cancel_wrong_phrase_and_eof_never_create_client(self):
        for answer in ('cancel','stage-offline wrong','generate-one wrong',EOFError()):
            handle,job=self.make()
            with patch.object(transport,'Client',side_effect=AssertionError('No client')):
                if isinstance(answer,BaseException):
                    result=job.prompt(mocked_dependencies={},input_fn=lambda _:(_ for _ in ()).throw(answer),emit=lambda _:None)
                else:result=self.run_job(job,answer=answer)
            self.assertEqual(self.calls,[])
            self.assertTrue(result['session_expired'])
            self.assertTrue(handle.report()['consumed'])

    def test_resource_or_dependency_failure_consumes_without_post(self):
        handle,job=self.make()
        with patch.object(handoff,'check_readiness',return_value={'ready':False}):result=self.run_job(job)
        self.assertEqual(self.calls,[]);self.assertTrue(result['mock_grant']['expired'])
        handle,job=self.make();result=self.run_job(job,dependencies={'mocked':True,'ready':False})
        self.assertEqual(self.calls,[]);self.assertFalse(result['ready_for_human_review'])

    def test_source_change_after_confirmation_rejected(self):
        handle,job=self.make();answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        def confirm(_):
            (self.root/'note.txt').write_text('Keep')
            return answer
        result=job.prompt(mocked_dependencies={'mocked':True,'ready':True,'model':'qwen3:4b'},input_fn=confirm,emit=lambda _:None)
        self.assertEqual(self.calls,[]);self.assertFalse(result['ready_for_human_review'])
        self.assertEqual((self.root/'note.txt').read_text(),'Keep')

    def test_deadline_rechecked_at_actual_post_after_client_initialization(self):
        handle,job=self.make();clients=[]
        def delayed_client(**kwargs):
            client=ollama.Client(**kwargs);clients.append(client);self.now=61.0;return client
        with patch.object(transport,'Client',side_effect=delayed_client):result=self.run_job(job)
        self.assertEqual(self.calls,[])
        self.assertTrue(result['mock_grant']['expired'])
        self.assertFalse(result['mock_grant']['dispatched'])
        self.assertTrue(clients[0]._client.is_closed)
        self.assertEqual(handle.report()['applied_temporary_paths'],[])

    def test_generation_guard_released_before_regression_handoff(self):
        handle,job=self.make();active=[];order=[]
        @contextmanager
        def guard(kind):
            self.assertFalse(active);active.append(kind);order.append(kind)
            try:yield
            finally:active.pop()
        with patch.object(handoff,'workload_guard',side_effect=guard),\
             patch.object(coordinator,'workload_guard',side_effect=guard),\
             patch.object(review,'workload_guard',side_effect=guard):result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(order,['generation','regression','regression'])

    def test_bad_completion_never_stages_and_checkpoint_failure_cannot_replay(self):
        handle,job=self.make(lambda _:httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'length',
            'eval_count':4096,'message':{'role':'assistant','content':'{}'}}))
        result=self.run_job(job)
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(handle.report()['applied_temporary_paths'],[])
        handle,job=self.make();answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        with patch.object(review,'atomic_write',side_effect=OSError('Controlled checkpoint failure')):
            with self.assertRaises(OSError):self.run_job(job,answer=answer)
        self.assertEqual(self.calls,[])
        self.assertTrue(job.report()['session_expired'])
        with self.assertRaises(SafetyError):self.run_job(job,answer=answer)

    def test_no_native_handoff_or_saved_handle_construction(self):
        handle=self.open()
        with self.assertRaises(SafetyError):handoff.MockApprovalHandoff(handle,generation_profile='bounded-direct',mock_http=None)
        with self.assertRaises(SafetyError):handoff.MockApprovalHandoff(handle.report(),generation_profile='bounded-direct',mock_http=httpx.MockTransport(lambda _:None))


if __name__=='__main__':unittest.main()
