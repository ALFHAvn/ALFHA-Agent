"""Actual live-route control flow with mock HTTP only; no native network allowed."""
from contextlib import contextmanager,nullcontext
import json
import unittest
from unittest.mock import patch

import httpx

from git_checkpoints import SafetyError,_source_snapshot
import region_generation as generation
import region_review as review
import region_transport as transport
import test_region_review as fixtures

DIGEST='a'*64


def dependencies(digest=DIGEST):
    return {'ready':True,'checks':{'ollama_models':{'qwen3:4b':
        {'evidence':{'inventory':{'digest':digest}}}}}}


class LiveRouteTests(unittest.TestCase):
    def test_checklist_mode_change_after_binding_never_dispatches(self):
        handle=self.open()
        mock=httpx.MockTransport(lambda request: (_ for _ in ()).throw(AssertionError('No dispatch')))
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            implementation_checklist=True,mock_http=mock,clock=lambda:0.0)
        job._implementation_checklist=False
        result=self.run_job(job)
        self.assertEqual(result['mock_http_requests'],0)
        self.assertEqual(result['failure_domain'],'request_or_source_identity')
        self.assertTrue(result['authorization_expired']);self.assertTrue(handle.report()['workspace_discarded'])

    def test_selected_source_option_change_after_binding_never_dispatches(self):
        handle=self.open()
        mock=httpx.MockTransport(lambda request: (_ for _ in ()).throw(AssertionError('No dispatch')))
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            include_selected_source=True,mock_http=mock,clock=lambda:0.0)
        self.assertTrue(job.template()['prompt_version'].endswith('-selected-source-v1'))
        job._include_selected_source=False
        result=self.run_job(job)
        self.assertEqual(result['model_requests'],0)
        self.assertEqual(result['mock_http_requests'],0)
        self.assertEqual(result['failure_domain'],'request_or_source_identity')
        self.assertTrue(result['authorization_expired'])
        self.assertTrue(handle.report()['workspace_discarded'])

    def test_explicit_coder_uses_matching_inventory_digest_and_response_identity(self):
        model='qwen2.5-coder:3b-instruct-q4_K_M'
        for returned in (model,'qwen3:4b'):
            handle=self.open(); calls=[]
            def respond(request):
                calls.append(json.loads(request.content))
                return httpx.Response(200,json={'model':returned,'done':True,'done_reason':'stop','eval_count':30,
                    'message':{'role':'assistant','content':json.dumps(self.document(handle))}})
            job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
                model=model,mock_http=httpx.MockTransport(respond),clock=lambda:0.0)
            deps={'ready':True,'checks':{'ollama_models':{model:{'evidence':{'inventory':{'digest':DIGEST}}}}}}
            with patch.object(generation,'check_dependencies',return_value=deps):
                result=self.run_job(job)
            self.assertEqual(len(calls),1)
            self.assertEqual(calls[0]['model'],model)
            self.assertTrue(result['authorization_expired'])
            self.assertTrue(handle.report()['workspace_discarded'])
            if returned==model:
                self.assertTrue(result['ready_for_human_review'])
            else:
                self.assertEqual(result['failure_domain'],'response_schema')
                self.assertFalse(result['ready_for_human_review'])

    def test_coder_digest_mismatch_blocks_dispatch_without_fallback(self):
        model='qwen2.5-coder:3b-instruct-q4_K_M'
        handle=self.open()
        mock=httpx.MockTransport(lambda request: (_ for _ in ()).throw(AssertionError('No dispatch')))
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            model=model,mock_http=mock,clock=lambda:0.0)
        deps={'ready':True,'checks':{'ollama_models':{model:{'evidence':{'inventory':{'digest':'b'*64}}}}}}
        with patch.object(generation,'check_dependencies',return_value=deps):
            result=self.run_job(job)
        self.assertEqual(result['failure_domain'],'infrastructure_dependency')
        self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['authorization_expired'])

    tearDown=fixtures.OfflineAdapterTests.tearDown
    request=fixtures.OfflineAdapterTests.request
    open=fixtures.OfflineAdapterTests.open
    document=fixtures.OfflineAdapterTests.document

    def setUp(self):
        fixtures.OfflineAdapterTests.setUp(self)
        for name,fn in (('workload_guard',lambda _:nullcontext()),
                        ('check_readiness',lambda _:{'ready':True,'errors':[]}),
                        ('check_dependencies',lambda *a,**k:dependencies())):
            mocked=patch.object(generation,name,side_effect=fn);mocked.start();self.addCleanup(mocked.stop)
        # Defense against an accidental native test path: never instantiate a socket backend.
        native=patch.object(transport.httpx,'HTTPTransport',side_effect=AssertionError('No native socket backend in tests'))
        native.start();self.addCleanup(native.stop)
        self.now=0.0

    def make(self,handler=None):
        handle=self.open();self.calls=[]
        def respond(request):
            self.calls.append(request)
            if handler is not None:return handler(request)
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
                'message':{'role':'assistant','content':json.dumps(self.document(handle))}})
        mock=httpx.MockTransport(respond)
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            mock_http=mock,clock=lambda:self.now)
        return handle,job,mock

    def run_job(self,job,answer=None):
        if answer is None:answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        return job.prompt(input_fn=lambda _:answer,emit=lambda _:None)

    def focused(self):
        from git_checkpoints import _git
        for name in ('a.py','b.py'):
            (self.root/name).write_bytes(b'def value():\n    return 1\n')
        _git(self.root,'add','a.py','b.py')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','-m','Prepare focused mock route')
        handle=review.open_region_review(self.request(),[{'filename':name,'start_line':1,'end_line':2} for name in ('a.py','b.py')])
        self.reports.append(handle.report_path);self.calls=[]
        def respond(request):
            self.calls.append(request)
            changes=[{'operation':'replace_region','region_id':rid,'new_lines':['def value():','    return 2']} for rid in handle.preview()['regions']]
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':30,
                'message':{'role':'assistant','content':json.dumps({'version':3,'changes':changes})}})
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            mock_http=httpx.MockTransport(respond),clock=lambda:self.now,presentation='function-focused-v1')
        return handle,job

    def test_focused_presentation_uses_same_mock_gate_and_scoped_staging(self):
        handle,job=self.focused();before=_source_snapshot(self.root)
        result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review'],result)
        self.assertEqual(result['model_requests'],0);self.assertEqual(result['mock_http_requests'],1)
        self.assertTrue(result['authorization_expired']);self.assertTrue(result['workspace_discarded'])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertIn('function-focused-v1',job.template()['prompt_version'])

    def test_changed_presentation_cannot_dispatch_after_confirmation(self):
        handle,job=self.focused();job._presentation='legacy'
        result=self.run_job(job)
        self.assertEqual(result['status'],'rejected')
        self.assertFalse(self.calls);self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['authorization_expired'])

    def test_confirmed_mock_sdk_path_preserves_real_counts_and_sources(self):
        before=_source_snapshot(self.root);handle,job,_=self.make();result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['model_requests'],0)
        self.assertEqual(result['mock_http_requests'],1)
        self.assertEqual(len(self.calls),1)
        self.assertTrue(result['authorization_expired'])
        self.assertFalse(result['approval']['live_generation_authorized'])
        self.assertFalse(result['approval']['native_request_permitted'])
        self.assertTrue(result['transport']['client_close_completed'])
        self.assertFalse(result['transport']['native_network_enabled'])
        self.assertEqual(result['budget_used'],2)
        self.assertEqual(result['metrics_origin'],'Mock HTTP fixture')
        self.assertEqual(handle.report()['region_generation'],result)
        self.assertEqual(_source_snapshot(self.root),before)
        with self.assertRaises(SafetyError):self.run_job(job,answer='cancel')

    def test_opt_in_scope_example_is_bound_and_reverified_in_mock_route(self):
        handle=self.open();requests=[]
        def respond(request):
            requests.append(json.loads(request.content))
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
                'message':{'role':'assistant','content':json.dumps(self.document(handle))}})
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            include_scope_example=True,mock_http=httpx.MockTransport(respond))
        self.assertTrue(job.template()['prompt_version'].endswith('-scope-example-1'))
        result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['model_requests'],0);self.assertEqual(result['mock_http_requests'],1)
        self.assertIn('Scope preservation example',requests[0]['messages'][0]['content'])
        self.assertTrue(result['authorization_expired'])

    def test_changed_scope_example_option_cannot_dispatch(self):
        handle,job,_=self.make()
        job._include_scope_example=True
        result=self.run_job(job)
        self.assertEqual(result['model_requests'],0);self.assertEqual(result['mock_http_requests'],0)
        self.assertTrue(result['authorization_expired'])
        self.assertTrue(any('changed' in message for message in result['errors']))

    def test_native_mode_cancel_and_wrong_digest_never_create_transport(self):
        for answer in ('cancel','generate-one wrong','stage-offline wrong'):
            handle=self.open();job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST)
            with patch.object(generation,'RegionLoopbackTransport',side_effect=AssertionError('No transport before approval')):
                result=self.run_job(job,answer)
            self.assertEqual(result['model_requests'],0)
            self.assertTrue(result['authorization_expired'])
            self.assertTrue(handle.report()['consumed'])

    def test_fresh_ids_preserve_template_but_change_wire_digest(self):
        a,first,_=self.make();b,second,_=self.make()
        self.assertEqual(first.template(),second.template())
        self.assertNotEqual(first.preview()['prepared_request']['payload_sha256'],second.preview()['prepared_request']['payload_sha256'])
        template=first.template();template['request']['description']='changed'
        self.assertNotEqual(first.template(),template)
        self.assertTrue(first.template()['allows_fresh_region_ids'])

    def test_model_identity_and_readiness_fail_closed_without_post(self):
        handle,job,_=self.make()
        with patch.object(generation,'check_dependencies',return_value=dependencies('b'*64)):
            result=self.run_job(job)
        self.assertEqual(self.calls,[]);self.assertEqual(result['failure_domain'],'infrastructure_dependency')
        handle,job,_=self.make()
        with patch.object(generation,'check_readiness',side_effect=[{'ready':True},{'ready':False}]):
            result=self.run_job(job)
        self.assertEqual(self.calls,[]);self.assertEqual(result['failure_domain'],'infrastructure_resource')
        self.assertTrue(result['approval']['expired'])

    def test_source_change_after_confirmation_rejected_and_preserved(self):
        handle,job,_=self.make();answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        def confirm(_):
            (self.root/'note.txt').write_text('Keep');return answer
        result=job.prompt(input_fn=confirm,emit=lambda _:None)
        self.assertEqual(self.calls,[])
        self.assertEqual(result['failure_domain'],'request_or_source_identity')
        self.assertEqual((self.root/'note.txt').read_text(),'Keep')

    def test_expiry_during_preflight_cannot_dispatch(self):
        handle,job,_=self.make()
        def delayed(*a,**k):self.now=61.0;return dependencies()
        with patch.object(generation,'check_dependencies',side_effect=delayed):result=self.run_job(job)
        self.assertEqual(self.calls,[])
        self.assertTrue(result['approval']['expired'])
        self.assertFalse(result['approval']['dispatched'])
        self.assertFalse(result['transport']['client_created'])

    def test_missing_completion_and_native_calls_preserve_response_without_staging(self):
        for mode in ('completion','native','unicode'):
            def handler(_):
                raw={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
                    'message':{'role':'assistant','content':'{}'}}
                if mode=='completion':raw.pop('done_reason')
                if mode=='native':raw['message']['tool_calls']=[{'function':{'name':'write_file','arguments':{}}}]
                if mode=='unicode':raw['message']['content']='\ud800'
                return httpx.Response(200,content=json.dumps(raw,ensure_ascii=True).encode())
            handle,job,_=self.make(handler);result=self.run_job(job)
            self.assertFalse(result['ready_for_human_review'])
            self.assertEqual(handle.report()['applied_temporary_paths'],[])
            self.assertTrue('raw_response' in result or 'invalid_response_escaped_json' in result)

    def test_timeout_and_close_failure_preserve_evidence_and_stop(self):
        def timeout(_):raise httpx.ReadTimeout('Controlled mock timeout')
        handle,job,_=self.make(timeout);result=self.run_job(job)
        self.assertEqual(result['mock_http_requests'],1)
        self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['transport']['client_close_completed'])
        self.assertTrue(result['approval']['expired'])
        handle,job,mock=self.make()
        with patch.object(mock,'close',side_effect=OSError('Controlled closure failure')):
            result=self.run_job(job)
        self.assertIn('raw_response',result)
        self.assertEqual(result['responses_received'],1)
        self.assertFalse(result['transport']['client_close_completed'])
        self.assertEqual(handle.report()['applied_temporary_paths'],[])

    def test_guards_do_not_nest_and_handoff_resource_failure_stops(self):
        handle,job,_=self.make();active=[];order=[]
        @contextmanager
        def guard(kind):
            self.assertFalse(active);active.append(kind);order.append(kind)
            try:yield
            finally:active.pop()
        with patch.object(generation,'workload_guard',side_effect=guard),patch.object(review,'workload_guard',side_effect=guard):
            result=self.run_job(job)
        self.assertTrue(result['ready_for_human_review']);self.assertEqual(order,['generation','regression'])
        handle,job,_=self.make()
        with patch.object(review,'check_readiness',return_value={'ready':False}):result=self.run_job(job)
        self.assertEqual(result['failure_domain'],'infrastructure_resource')
        self.assertFalse(result['ready_for_human_review'])

    def test_checkpoint_failure_before_dispatch_and_saved_handle_rejection(self):
        handle,job,_=self.make();answer='generate-one '+job.preview()['prepared_request']['payload_sha256']
        with patch.object(review,'atomic_write',side_effect=OSError('Controlled checkpoint failure')):
            with self.assertRaises(OSError):self.run_job(job,answer)
        self.assertEqual(self.calls,[]);self.assertTrue(job.report()['authorization_expired'])
        handle=self.open()
        with self.assertRaises(SafetyError):generation.LiveRegionReview(handle.report(),generation_profile='bounded-direct',expected_model_digest=DIGEST)

    def test_mock_live_route_grant_cannot_be_redeemed_for_native_network(self):
        handle,job,_=self.make();binding=job._binding
        grant=transport._make_live_grant(handle,binding,lambda:0.0,native_allowed=False)
        grant.claim(handle,binding)
        wrapper=transport.RegionLoopbackTransport()
        with self.assertRaises(SafetyError):wrapper.send_once(job._prepared,expected_payload_sha256=job._prepared['payload_sha256'],live_grant=grant)
        self.assertFalse(wrapper.report()['client_created'])
        self.assertTrue(grant.report()['expired'])

    def test_native_branch_control_flow_uses_explicit_mock_socket_backend(self):
        handle=self.open();calls=[]
        def respond(request):
            calls.append(request)
            return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':100,
                'message':{'role':'assistant','content':json.dumps(self.document(handle))}})
        mock=httpx.MockTransport(respond)
        job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',expected_model_digest=DIGEST,
            clock=lambda:0.0)
        # Explicitly replace the socket factory, never instantiate a real socket backend.
        with patch.object(transport.httpx,'HTTPTransport',return_value=mock) as socket_factory:
            result=self.run_job(job)
        socket_factory.assert_called_once_with(retries=0,trust_env=False)
        self.assertEqual(len(calls),1)
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['model_requests'],1)  # Native-branch counter under a mocked backend only.
        self.assertEqual(result['mock_http_requests'],0)
        self.assertTrue(result['authorization_expired'])
        self.assertFalse(result['approval']['live_generation_authorized'])
        self.assertFalse(result['transport']['native_network_enabled'])


if __name__=='__main__':unittest.main()
