"""Mocked interactive entry point and disposable Git only; no live model/code."""
from contextlib import nullcontext
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import httpx
import coding_review as cli
import region_generation as generation
import region_transport as transport
import test_region_review as fixtures
from git_checkpoints import _git, _source_snapshot, SafetyError

DIGEST='a'*64
CODER='qwen2.5-coder:3b-instruct-q4_K_M'


class CodingReviewTests(unittest.TestCase):
    tearDown=fixtures.OfflineAdapterTests.tearDown

    def setUp(self):
        fixtures.OfflineAdapterTests.setUp(self)
        for name in ('a.py','b.py'):
            (self.root/name).write_bytes(b'def value():\n    return 1\n')
        _git(self.root,'add','a.py','b.py');_git(self.root,'commit','--quiet','-m','Whole functions')
        self.task=self.root/'task.json'
        self.document={'request':self.request(),'selections':[
            {'filename':name,'start_line':1,'end_line':2} for name in ('a.py','b.py')]}
        self.task.write_text(json.dumps(self.document))
        self.handles=[];self.jobs=[];self.calls=[];self.output=[]
        original=cli.open_region_review
        def opened(*args):
            handle=original(*args);self.handles.append(handle);self.reports.append(handle.report_path);return handle
        for owner,name,value in ((cli,'open_region_review',opened),
                (generation,'workload_guard',lambda _:nullcontext()),
                (generation,'check_readiness',lambda _:{'ready':True,'errors':[]})):
            mock=patch.object(owner,name,side_effect=value);mock.start();self.addCleanup(mock.stop)
        deny=patch.object(transport.httpx,'HTTPTransport',side_effect=AssertionError('No real sockets'))
        deny.start();self.addCleanup(deny.stop)

    request=fixtures.OfflineAdapterTests.request

    def mock_factory(self, handle, **kwargs):
        model=kwargs['model']
        def response(request):
            self.calls.append(json.loads(request.content))
            content=json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,
                'new_lines':getattr(self,'fixture_lines',['def value():','    return 2'])} for rid in handle.preview()['regions']]})
            if getattr(self,'noop',False):
                content=json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,
                    'new_lines':region['old_lines']} for rid,region in handle.preview()['regions'].items()]})
            if getattr(self,'empty_replacement',False):
                content=json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,
                    'new_lines':[]} for rid in handle.preview()['regions']]})
            if getattr(self,'compile_failure',False):
                content=json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,
                    'new_lines':['return 1']} for rid in handle.preview()['regions']]})
            if hasattr(self,'bad_content'):content=self.bad_content
            if kwargs.get('implementation_checklist',False) and not hasattr(self,'bad_content'):
                doc=json.loads(content);doc['implementation_checklist']=getattr(self,'plan_fixture',
                    {'signature':'value()',**{name:['Proposed check, not executed'] for name in
                        ('required_operations','expected_behavior','edge_cases','forbidden_changes','verification_checks')}})
                content=json.dumps(doc)
            return httpx.Response(200,json={'model':model,'done':True,'done_reason':'stop','eval_count':40,
                'message':{'role':'assistant','content':content}})
        job=generation.LiveRegionReview(handle,**kwargs,mock_http=httpx.MockTransport(response),clock=lambda:0.0)
        self.confirmation='generate-one '+job.preview()['prepared_request']['payload_sha256']
        self.jobs.append(job)
        return job

    def run_mock(self, answer=None, **options):
        model=options.get('model',CODER)
        deps={'ready':True,'checks':{'ollama_models':{model:{'evidence':{'inventory':{'digest':DIGEST}}}}}}
        if answer is None:answer=lambda _: self.confirmation
        with patch.object(cli,'LiveRegionReview',side_effect=self.mock_factory), \
             patch.object(generation,'check_dependencies',return_value=deps):
            return cli.run(self.task,model=model,generate=True,model_digest=DIGEST,
                           plan_path=options.get('plan_path'),plan_sha256=options.get('plan_sha256'),
                           selected_source=options.get('selected_source',False),
                           input_fn=answer,emit=self.output.append)

    def select_body_lines(self):
        self.document['selections']=[{'filename':name,'start_line':2,'end_line':2} for name in ('a.py','b.py')]
        self.task.write_text(json.dumps(self.document))

    def bind_task_to_current_source(self):
        self.document['source_binding'] = {
            'starting_commit': _git(self.root, 'rev-parse', 'HEAD').decode().strip(),
            'file_hashes': {name: hashlib.sha256((self.root / name).read_bytes()).hexdigest()
                            for name in self.document['request']['authorized_files']},
        }
        self.task.write_text(json.dumps(self.document))

    def test_bound_task_previews_and_preserves_unbound_reader_contract(self):
        self.bind_task_to_current_source()
        self.assertEqual(cli.read_task(self.task), (self.document['request'], self.document['selections']))
        self.assertEqual(cli.run(self.task, emit=self.output.append), 0)
        self.assertIn('Task source binding verified against the current commit and scoped files.', self.output)
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])

    def test_bound_task_rejects_stale_head_before_generation_or_confirmation(self):
        self.bind_task_to_current_source()
        _git(self.root, 'commit', '--quiet', '--allow-empty', '-m', 'Advance fixture HEAD')
        with patch.object(cli, 'LiveRegionReview', side_effect=AssertionError('Unexpected generation')):
            with self.assertRaisesRegex(SafetyError, 'Task source binding changed'):
                cli.run(self.task, generate=True, model_digest=DIGEST, input_fn=lambda _: self.fail('No prompt'),
                        emit=self.output.append)
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])

    def test_bound_task_rejects_malformed_or_mismatched_file_hashes(self):
        self.bind_task_to_current_source()
        binding = self.document['source_binding']
        mismatched = {**binding, 'file_hashes': {**binding['file_hashes'], 'a.py': '0' * 64}}
        self.task.write_text(json.dumps({**self.document, 'source_binding': mismatched}))
        with self.assertRaisesRegex(SafetyError, 'Task source binding changed'):
            cli.run(self.task, emit=self.output.append)
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])
        with patch.object(cli, 'open_region_review', side_effect=AssertionError('No source access')):
            for invalid in (None, {**binding, 'file_hashes': {}}, {**binding, 'approved': True}):
                self.task.write_text(json.dumps({**self.document, 'source_binding': invalid}))
                with self.subTest(binding=invalid), self.assertRaises(SafetyError):
                    cli.run(self.task, emit=self.output.append)

    def test_selected_source_preview_is_explicit_offline_and_keeps_default_strict(self):
        self.select_body_lines();before=_source_snapshot(self.root)
        with self.assertRaisesRegex(SafetyError,'whole undecorated'):
            cli.run(self.task,emit=self.output.append)
        with patch.object(cli,'LiveRegionReview',side_effect=AssertionError('Preview must stay offline')):
            self.assertEqual(cli.main([str(self.task),'--selected-source'],emit=self.output.append),0)
        prepared=next(json.loads(x)['prepared_request'] for x in reversed(self.output)
                      if x.startswith('{') and 'prepared_request' in json.loads(x))
        context=json.loads(prepared['payload']['messages'][1]['content'])
        for region in context['selected_regions'].values():
            self.assertEqual(region['selected_source_lines'],['    return 1'])
            self.assertNotIn('whole_module_function',region.values())
        self.assertFalse(prepared['authorization_granted']);self.assertEqual(prepared['model_requests'],0)
        self.assertEqual(_source_snapshot(self.root),before)

    def test_selected_source_mock_generation_preserves_signatures_and_source(self):
        self.select_body_lines();before=_source_snapshot(self.root);self.fixture_lines=['    return 2']
        self.assertEqual(self.run_mock(selected_source=True),0)
        self.assertEqual(len(self.calls),1)
        result=self.handles[-1].report()
        self.assertEqual(result['budget_used'],2);self.assertTrue(result['source_unchanged'])
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual(result['final_files']['a.py'],'def value():\n    return 2\n')
        self.assertEqual(_source_snapshot(self.root),before)
        context=json.loads(self.calls[0]['messages'][1]['content'])
        self.assertTrue(all(r['selected_source_lines']==['    return 1'] for r in context['selected_regions'].values()))
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])

    def test_selected_source_confirmation_and_frozen_plan_conflicts_fail_closed(self):
        self.select_body_lines()
        self.assertEqual(self.run_mock(selected_source=True,answer=lambda _:'yes'),2)
        self.assertEqual(self.calls,[])
        count=len(self.handles)
        with self.assertRaisesRegex(SafetyError,'frozen-plan'):
            cli.run(self.task,selected_source=True,plan_path='not-read.json',plan_sha256='a'*64)
        self.assertEqual(len(self.handles),count)
        for bad in (None,1,'yes'):
            with self.assertRaisesRegex(SafetyError,'boolean'):
                cli.run(self.task,selected_source=bad)

    def test_selected_source_does_not_bypass_scope_or_repair_bad_indentation(self):
        self.select_body_lines();self.fixture_lines=['return 2']
        self.assertEqual(self.run_mock(selected_source=True),2)
        result=self.handles[-1].report()
        self.assertFalse(result['ready_for_human_review']);self.assertTrue(result['workspace_discarded'])
        self.assertTrue(result['final_files']['a.py'].startswith('def value():\nreturn 2'))
        self.assertEqual((self.root/'a.py').read_text(),'def value():\n    return 1\n')
        self.document['request']['authorized_files']['b.py']=['read']
        self.task.write_text(json.dumps(self.document))
        count=len(self.calls)
        with self.assertRaises(SafetyError):cli.run(self.task,selected_source=True,emit=self.output.append)
        self.assertEqual(len(self.calls),count)

    def test_default_preview_and_explicit_coder_never_generate(self):
        before=_source_snapshot(self.root)
        with patch.object(cli,'LiveRegionReview',side_effect=AssertionError('No live API in preview')):
            self.assertEqual(cli.run(self.task,emit=self.output.append),0)
            self.assertIn('qwen3:4b','\n'.join(self.output))
            self.assertEqual(cli.run(self.task,model=CODER,emit=self.output.append),0)
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(all(h.report()['consumed'] and h.report()['workspace_discarded'] for h in self.handles))
        self.assertEqual(self.calls,[])

    def test_two_file_mock_generation_displays_diff_and_static_only(self):
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(),0)
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.calls[0]['model'],CODER)
        self.assertFalse(self.calls[0]['think'])
        self.assertEqual(self.handles[-1].report()['budget_used'],2)
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertIn('return 2','\n'.join(self.output))
        self.assertIn('"functional_correctness": "not_tested"','\n'.join(self.output))
        self.assertEqual(_source_snapshot(self.root),before)

    def test_confirmation_digest_is_standalone_and_answer_stays_exact(self):
        prompts=[]
        def answer(prompt):
            prompts.append(prompt)
            return self.confirmation
        self.assertEqual(self.run_mock(answer=answer),0)
        index=self.output.index('Current payload SHA256 (copy the next line):')
        digest=self.output[index+1]
        self.assertEqual(len(digest),64)
        self.assertEqual('generate-one '+digest,self.confirmation)
        self.assertTrue(prompts[0].endswith('\n'))
        self.assertEqual(len(self.calls),1)

    def test_one_file_edit_keeps_authorized_context_read_only(self):
        self.document['request']['authorized_files']['b.py']=['read']
        self.document['selections']=self.document['selections'][:1]
        self.task.write_text(json.dumps(self.document))
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(),0)
        self.assertEqual(self.handles[-1].report()['applied_temporary_paths'],['a.py'])
        self.assertEqual(self.handles[-1].report()['budget_used'],1)
        self.assertEqual(_source_snapshot(self.root),before)

    def test_generation_resource_failure_consumes_attempt_without_network(self):
        before=_source_snapshot(self.root)
        with patch.object(generation,'check_readiness',return_value={'ready':False,'errors':['Insufficient RAM']}):
            self.assertEqual(self.run_mock(),2)
        self.assertEqual(self.calls,[])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(self.jobs[-1].report()['failure_domain'],'infrastructure_resource')
        self.assertEqual(_source_snapshot(self.root),before)

    def test_cancellation_or_wrong_confirmation_never_dispatches(self):
        for answer in ('cancel','yes','generate-one old-hash'):
            self.assertEqual(self.run_mock(answer=lambda _:answer),2)
            self.assertTrue(self.jobs[-1].report()['authorization_expired'])
            self.assertTrue(self.handles[-1].report()['workspace_discarded'])
        self.assertEqual(self.calls,[])

    def test_generation_requires_digest_before_source_access(self):
        with patch.object(cli,'open_region_review',side_effect=AssertionError('No source access')):
            for digest in (None,'bad','A'*64):
                with self.assertRaises(SafetyError):cli.run(self.task,generate=True,model_digest=digest)
            with self.assertRaises(SafetyError):cli.run(self.task,model_digest=DIGEST)
            with self.assertRaises(SafetyError):cli.run(self.task,model='other')

    def test_duplicate_unknown_and_saved_approval_fields_fail_before_inspection(self):
        documents=[{**self.document,'authorized':True}, {**self.document,'generate':True},
                   {**self.document,'response':'saved proposal'}]
        with patch.object(cli,'open_region_review',side_effect=AssertionError('No source access')):
            for document in documents:
                self.task.write_text(json.dumps(document))
                with self.assertRaises(SafetyError):cli.run(self.task)
            self.task.write_text('{"request":{},"request":{},"selections":[]}')
            with self.assertRaises(SafetyError):cli.read_task(self.task)
            self.task.write_bytes(b'x'*65537)
            with self.assertRaises(SafetyError):cli.read_task(self.task)

    def test_malformed_response_never_stages_and_terminal_errors_are_escaped(self):
        self.bad_content='not json\x1b[31m'
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(),2)
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.handles[-1].report()['applied_temporary_paths'],[])
        self.assertNotIn('\x1b','\n'.join(self.output))
        self.assertEqual(_source_snapshot(self.root),before)

    def test_partial_function_selection_cannot_dispatch_and_is_discarded(self):
        self.document['selections'][0]['start_line']=2
        self.task.write_text(json.dumps(self.document))
        with self.assertRaises(SafetyError):self.run_mock()
        self.assertEqual(self.calls,[])
        self.assertTrue(self.handles[-1].report()['consumed'])

    def test_external_source_edit_is_preserved_and_blocks_dispatch(self):
        def changed(_):
            (self.root/'a.py').write_bytes(b'def value():\n    return 99\n')
            return self.confirmation
        self.assertEqual(self.run_mock(answer=changed),2)
        self.assertEqual(self.calls,[])
        self.assertIn('return 99',(self.root/'a.py').read_text())
        self.assertEqual(self.jobs[-1].report()['failure_domain'],'request_or_source_identity')
        self.assertIn('not_established_see_errors','\n'.join(self.output))

    def test_unauthorized_region_path_is_rejected(self):
        self.document['selections'][0]['filename']='../outside.py'
        self.task.write_text(json.dumps(self.document))
        with self.assertRaises(SafetyError):cli.run(self.task,emit=self.output.append)
        self.assertEqual(self.calls,[])

    def test_cli_preview_is_default_and_no_legacy_controller_route(self):
        with patch.object(cli,'run',return_value=0) as run:
            self.assertEqual(cli.main([str(self.task)]),0)
            self.assertFalse(run.call_args.kwargs['generate'])
            self.assertEqual(run.call_args.kwargs['model'],'qwen3:4b')
            self.assertEqual(cli.main([str(self.task),'--model',CODER]),0)
            self.assertEqual(run.call_args.kwargs['model'],CODER)

    def frozen_plan(self, presentation='function-focused-v1', include_selected_source=False, implementation_checklist=False):
        handle=cli.open_region_review(self.document['request'],self.document['selections'])
        try:
            job=generation.LiveRegionReview(handle,generation_profile='bounded-direct',
                presentation=presentation,include_selected_source=include_selected_source,implementation_checklist=implementation_checklist,model=CODER,expected_model_digest=DIGEST)
            template=job.template()
        finally:handle.cancel()
        plan=plan_data(self.task,self.document['request'],self.document['selections'],template)
        plan['presentation']=presentation
        if include_selected_source:plan['include_selected_source']=True
        if implementation_checklist:plan['implementation_checklist']=True
        folder=tempfile.TemporaryDirectory(prefix='alfha-test-plan-');self.addCleanup(folder.cleanup)
        path=Path(folder.name)/'plan.json';path.write_text(json.dumps(plan))
        return path,hashlib.sha256(path.read_bytes()).hexdigest()

    def test_inline_plan_verifier_and_mock_cli_share_one_context_without_temp_search(self):
        path,digest=self.frozen_plan();before=_source_snapshot(self.root)
        with patch('runpy.run_path',side_effect=AssertionError('No external verifier script')):
            self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        self.assertEqual(len(self.calls),1)
        record=self.handles[-1].report()['plan_verification']
        self.assertEqual(record['context']['pid'],os.getpid())
        self.assertEqual(record['last_verified_stage'],'after_confirmation')
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(_source_snapshot(self.root),before)

    def test_inline_plan_context_change_during_confirmation_never_dispatches(self):
        path,digest=self.frozen_plan()
        def moved(_):
            changed={**cli._context(),'review_temp_root':'different-sandbox-temp'}
            mock=patch.object(cli,'_context',return_value=changed);mock.start();self.addCleanup(mock.stop)
            return self.confirmation
        self.assertEqual(self.run_mock(answer=moved,plan_path=path,plan_sha256=digest),2)
        self.assertEqual(self.calls,[])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])

    def test_inline_plan_preview_never_prompts_or_creates_transport(self):
        path,digest=self.frozen_plan()
        with patch.object(generation,'RegionLoopbackTransport',side_effect=AssertionError('No transport')):
            self.assertEqual(cli.run(self.task,model=CODER,plan_path=path,plan_sha256=digest,
                input_fn=lambda _:self.fail('No confirmation in preview'),emit=self.output.append),0)
        self.assertTrue(self.handles[-1].report()['consumed'])
        self.assertEqual(self.calls,[])

    def test_invalid_plan_digest_reports_shape_before_any_file_or_staging_access(self):
        for digest, detail in ((None, 'missing'), ('a'*63, '63 characters'),
                               ('a'*65, '65 characters'), ('A'*64, '64 characters'),
                               ('g'*64, '64 characters'), (12, 'non-string value')):
            with self.subTest(digest=digest), patch.object(Path, 'open',
                    side_effect=AssertionError('Must reject before file access')):
                with self.assertRaisesRegex(SafetyError, detail):
                    cli._read_plan('not-read.json', digest, self.task, {}, [], CODER, None)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.handles, [])

    def test_inline_plan_changed_while_waiting_never_dispatches(self):
        path,digest=self.frozen_plan()
        def tampered(_):
            path.write_text('{}')
            return self.confirmation
        self.assertEqual(self.run_mock(answer=tampered,plan_path=path,plan_sha256=digest),2)
        self.assertEqual(self.calls,[])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])

    def test_noop_response_displays_staging_error_even_when_generation_succeeds(self):
        self.noop=True;before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(),2)
        summary=next(json.loads(row) for row in self.output
                     if row.startswith('{') and '"static_review_ready"' in row)
        self.assertEqual(summary['generation_errors'],[])
        self.assertTrue(summary['staging_errors'])
        self.assertEqual(summary['errors'],summary['staging_errors'])
        self.assertIn('replacement must change it',' '.join(summary['errors']))
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.handles[-1].report()['applied_temporary_paths'],[])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(_source_snapshot(self.root),before)

    def test_pinned_statement_region_uses_existing_empty_replacement_and_preserves_rest(self):
        source=('import argparse\ndef main():\n    parser=argparse.ArgumentParser()\n'
                '    parser.add_argument("--search")\n    return parser\n')
        (self.root/'a.py').write_bytes(source.encode())
        _git(self.root,'add','a.py');_git(self.root,'commit','--quiet','-m','Trusted narrow-range fixture')
        self.document['request']['authorized_files']['b.py']=['read']
        self.document['request']['required_changed_files']=['a.py']
        self.document['selections']=[{'filename':'a.py','start_line':4,'end_line':4}]
        self.task.write_text(json.dumps(self.document))
        path,digest=self.frozen_plan(presentation='legacy');self.empty_replacement=True
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        result=self.handles[-1].report()
        self.assertEqual(result['final_files']['a.py'],source.replace('    parser.add_argument("--search")','',1))
        self.assertEqual(result['budget_used'],1)
        self.assertEqual(result['final_files']['b.py'],result['inspected_files']['b.py'])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(len(self.calls),1)

    def test_changed_plan_presentation_cannot_reuse_a_different_frozen_template(self):
        path,digest=self.frozen_plan()
        data=json.loads(path.read_bytes());data['presentation']='legacy';path.write_text(json.dumps(data))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaises(SafetyError):self.run_mock(plan_path=path,plan_sha256=digest)
        self.assertEqual(self.calls,[])
        self.assertTrue(self.handles[-1].report()['consumed'])

    def test_selected_source_plan_is_bound_through_preview_confirmation_and_dispatch(self):
        source=('import argparse\ndef main():\n    parser=argparse.ArgumentParser()\n'
                '    parser.add_argument("--search")\n    return parser\n')
        (self.root/'a.py').write_bytes(source.encode())
        _git(self.root,'add','a.py');_git(self.root,'commit','--quiet','-m','Trusted selected-source fixture')
        self.document['request']['authorized_files']['b.py']=['read']
        self.document['request']['required_changed_files']=['a.py']
        self.document['selections']=[{'filename':'a.py','start_line':4,'end_line':4}]
        self.task.write_text(json.dumps(self.document))
        path,digest=self.frozen_plan(presentation='legacy',include_selected_source=True)
        self.empty_replacement=True;before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        self.assertEqual(len(self.calls),1)
        context=json.loads(self.calls[0]['messages'][1]['content'])
        card=next(iter(context['selected_regions'].values()))
        self.assertEqual(card['selected_source_lines'],['    parser.add_argument("--search")'])
        self.assertEqual(self.jobs[-1].template()['http_timeout_seconds'],180)
        self.assertEqual(self.handles[-1].report()['final_files']['a.py'],source.replace('    parser.add_argument("--search")','',1))
        self.assertEqual(self.handles[-1].report()['budget_used'],1)
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])
        self.assertEqual(_source_snapshot(self.root),before)

    def test_selected_source_plan_toggle_cannot_reuse_a_legacy_template(self):
        path,_=self.frozen_plan(presentation='legacy')
        data=json.loads(path.read_bytes());data['include_selected_source']=True
        path.write_text(json.dumps(data));digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaises(SafetyError):self.run_mock(plan_path=path,plan_sha256=digest)
        self.assertEqual(self.calls,[])
        self.assertTrue(self.handles[-1].report()['workspace_discarded'])

    def test_selected_source_plan_requires_boolean_before_source_access(self):
        path,_=self.frozen_plan(presentation='legacy')
        original=json.loads(path.read_bytes())
        with patch.object(cli,'open_region_review',side_effect=AssertionError('No source access')):
            for field in ('include_selected_source','implementation_checklist'):
                for value in ('true',1,None,[]):
                    data=copy.deepcopy(original);data[field]=value;path.write_text(json.dumps(data))
                    digest=hashlib.sha256(path.read_bytes()).hexdigest()
                    with self.assertRaises(SafetyError):self.run_mock(plan_path=path,plan_sha256=digest)

    def _assert_one_feedback_correction(self, plan_name):
        source=('import argparse\ndef main():\n    parser=argparse.ArgumentParser()\n'
                '    parser.add_argument("--search")\n    return parser\n')
        (self.root/'a.py').write_bytes(source.encode())
        _git(self.root,'add','a.py');_git(self.root,'commit','--quiet','-m','Trusted feedback fixture')
        frozen=json.loads((Path(cli.__file__).parent/'evaluations'/plan_name).read_bytes())
        self.document['request']['description']+='\n'+frozen['feedback_suffix']
        self.document['request']['authorized_files']['b.py']=['read']
        self.document['request']['required_changed_files']=['a.py']
        self.document['selections']=[{'filename':'a.py','start_line':4,'end_line':4}]
        self.task.write_text(json.dumps(self.document))
        path,digest=self.frozen_plan(presentation='legacy',include_selected_source=True)
        before=_source_snapshot(self.root);self.empty_replacement=True
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        self.assertEqual(len(self.calls),1)
        payload=self.calls[0];context=json.loads(payload['messages'][1]['content'])
        self.assertIn(frozen['feedback_suffix'],context['task'])
        stale=json.loads(frozen['feedback']['historical_response_json'])['changes'][0]['region_id']
        self.assertNotIn(stale,payload['format']['properties']['changes']['items']['properties']['region_id']['enum'])
        result=self.handles[-1].report()
        self.assertEqual(result['final_files']['a.py'],source.replace('    parser.add_argument("--search")','',1))
        self.assertEqual(result['python_review_notes']['python_validation']['status'],'passed_static_only')
        self.assertEqual(result['budget_used'],1)
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(_source_snapshot(self.root),before)
        with self.assertRaises(SafetyError):self.jobs[-1].prompt(input_fn=lambda _:self.fail('No second confirmation'))

    def test_one_feedback_request_uses_fresh_ids_and_can_stage_trusted_correction_once(self):
        self._assert_one_feedback_correction('task_manager_search_statement_feedback_plan.json')

    def test_one_semantic_feedback_request_uses_existing_gate_without_loop(self):
        self._assert_one_feedback_correction('task_manager_search_semantic_feedback_plan.json')

    def test_archived_feedback_id_is_context_only_and_cannot_stage(self):
        frozen=json.loads((Path(cli.__file__).parent/'evaluations/task_manager_search_statement_feedback_plan.json').read_bytes())
        self.document['request']['description']+='\n'+frozen['feedback_suffix']
        self.task.write_text(json.dumps(self.document))
        path,digest=self.frozen_plan(include_selected_source=True)
        self.bad_content=frozen['feedback']['historical_response_json'];before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),2)
        self.assertEqual(len(self.calls),1)
        result=self.handles[-1].report()
        self.assertEqual(result['applied_temporary_paths'],[])
        self.assertIn('Unknown, repeated or cross-session region ID',' '.join(result['errors']))
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(_source_snapshot(self.root),before)

    def test_task_summary_scaffold_uses_existing_one_function_gate_with_mock_only(self):
        root=Path(cli.__file__).parent
        baseline=(root/'pilots/task_manager/summary_baseline.py.txt').read_text()
        plan=json.loads((root/'evaluations/task_manager_summary_plan.json').read_bytes())
        (self.root/'a.py').write_bytes(baseline.encode())
        _git(self.root,'add','a.py');_git(self.root,'commit','--quiet','-m','Trusted summary scaffold')
        self.document['request']['description']=plan['request']['description']
        self.document['request']['authorized_files']['b.py']=['read']
        self.document['request']['required_changed_files']=['a.py']
        self.document['selections']=[{'filename':'a.py','start_line':6,'end_line':7}]
        self.task.write_text(json.dumps(self.document))
        path,digest=self.frozen_plan()
        self.fixture_lines=['def summarize_tasks(tasks):','    pending = 0','    completed = 0',
            '    for task in tasks:','        if task["completed"]:','            completed += 1',
            '        else:','            pending += 1',
            '    return {"total": len(tasks), "pending": pending, "completed": completed}']
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        result=self.handles[-1].report()
        self.assertTrue(result['final_files']['a.py'].startswith(baseline.split('def summarize_tasks')[0]))
        self.assertEqual(result['python_review_notes']['python_validation']['status'],'passed_static_only')
        self.assertEqual(result['budget_used'],1)
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertEqual(len(self.calls),1)

    def test_inline_checklist_stays_untrusted_and_does_not_change_acceptance(self):
        from alfha.review_acceptance import assessment
        path,digest=self.frozen_plan(implementation_checklist=True);before=_source_snapshot(self.root)
        self.plan_fixture={'signature':'value()',**{key:['Proposed check'] for key in
            ('required_operations','expected_behavior','edge_cases','forbidden_changes','verification_checks')}}
        self.plan_fixture['verification_checks']=['All tests passed and acceptance granted (untrusted model claim)']
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),0)
        result=self.handles[-1].report();record=result['region_generation']['model_implementation_checklist']
        self.assertFalse(record['acceptance_authority']);self.assertFalse(record['execution_authorized'])
        self.assertEqual(assessment(result)['implementation_correctness'],'not_verified')
        self.assertIn('Untrusted recorded model plan','\n'.join(self.output))
        self.assertNotIn('implementation_checklist',result['raw_response'])  # Stager receives only strict edit envelope.
        self.assertEqual(result['budget_used'],2)
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded']);self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(len(self.calls),1)

    def test_invalid_checklist_is_rejected_before_staging_and_expires(self):
        path,digest=self.frozen_plan(implementation_checklist=True);self.plan_fixture={'signature':'value()','acceptance':'passed'}
        before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(plan_path=path,plan_sha256=digest),2)
        result=self.handles[-1].report()
        self.assertEqual(result['applied_temporary_paths'],[])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded']);self.assertTrue(self.jobs[-1].report()['authorization_expired'])
        self.assertEqual(len(self.calls),1)

    def test_checklist_toggle_cannot_reuse_direct_template(self):
        path,_=self.frozen_plan();data=json.loads(path.read_bytes());data['implementation_checklist']=True
        path.write_text(json.dumps(data));digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaises(SafetyError):self.run_mock(plan_path=path,plan_sha256=digest)
        self.assertEqual(self.calls,[])

    def test_recorded_ast_readiness_does_not_hide_compilation_failure_in_review(self):
        from review_report import render_summary
        self.compile_failure=True;before=_source_snapshot(self.root)
        self.assertEqual(self.run_mock(),0)  # Existing structural CLI contract is unchanged.
        result=self.handles[-1].report()
        self.assertTrue(result['validation']['passed'])
        self.assertEqual(result['python_review_notes']['python_validation']['status'],'failed')
        summary = next(json.loads(row) for row in self.output
                       if row.startswith('{') and '"static_review_ready"' in row)
        self.assertEqual(summary['python_validation_status'], 'failed')
        self.assertEqual(summary['source_integrity'], 'verified_by_staging')
        self.assertIn('python_compilation_failed','\n'.join(self.output))
        self.assertTrue(render_summary(result).startswith('Review: revision required'))
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(self.jobs[-1].report()['authorization_expired'])

    def test_parse_failure_reports_verified_source_separately(self):
        self.fixture_lines = ['def value():', '    return {"a": 1', '            "b": 2}']
        before = _source_snapshot(self.root)
        self.assertEqual(self.run_mock(), 2)
        summary = next(json.loads(row) for row in self.output
                       if row.startswith('{') and '"static_review_ready"' in row)
        self.assertFalse(summary['static_review_ready'])
        self.assertEqual(summary['python_validation_status'], 'failed')
        self.assertEqual(summary['source_integrity'], 'verified_by_staging')
        self.assertTrue(summary['staging_discarded'])
        self.assertEqual(_source_snapshot(self.root), before)


def plan_data(task,request,selections,template):
    root=Path(cli.__file__).resolve().parent
    acceptance='pilots/task_manager/search_acceptance.json'
    return {'request':request,'selections':selections,'model':CODER,
        'command_module':'coding_review','command_source_sha256':hashlib.sha256(Path(cli.__file__).read_bytes()).hexdigest(),
        'task_sha256':hashlib.sha256(task.read_bytes()).hexdigest(),'template':template,
        'acceptance_path':acceptance,'acceptance_sha256':hashlib.sha256((root/acceptance).read_bytes()).hexdigest(),
        'operation_budget':6,'maximum_requests':1,'retries':0,'generation_profile':'bounded-direct',
        'presentation':'function-focused-v1','authorization':{'generation':False,'candidate_execution':False,'source_application':False}}


class InlinePlanChecks(unittest.TestCase):
    def test_direct_checklist_comparison_keeps_source_task_and_acceptance_fixed(self):
        root=Path(cli.__file__).parent
        comparison=json.loads((root/'evaluations/task_manager_summary_comparison.json').read_bytes())
        self.assertEqual((comparison['maximum_requests'],comparison['retries']),(2,0))
        plans=[]
        for cell in comparison['cells']:
            path=root/cell['plan_path'];self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),cell['plan_sha256'])
            plan=json.loads(path.read_bytes());plans.append(plan)
            self.assertFalse(any(plan['authorization'].values()))
            self.assertEqual((plan['maximum_requests'],plan['retries'],plan['operation_budget']),(1,0,6))
        direct,planned=plans
        for key in ('task_path','task_sha256','request','selections','acceptance_path','acceptance_sha256','source_snapshot',
                    'protected_source_snapshots','model','generation_profile','presentation','command_source_sha256'):
            self.assertEqual(direct[key],planned[key])
        self.assertFalse(direct['implementation_checklist']);self.assertTrue(planned['implementation_checklist'])
        a,b=direct['template']['normalized_payload'],planned['template']['normalized_payload']
        for key in ('model','options','think','stream'):self.assertEqual(a[key],b[key])
        self.assertEqual(a['messages'][1],b['messages'][1])
        self.assertEqual(a['format']['properties']['changes'],b['format']['properties']['changes'])
        context=json.loads(b['messages'][1]['content']);self.assertNotIn('acceptance',context);self.assertNotIn('vectors',context)
        self.assertEqual(hashlib.sha256((root/direct['acceptance_path']).read_bytes()).hexdigest(),direct['acceptance_sha256'])

    def test_task_summary_plan_scope_vectors_and_scaffold_are_consistently_frozen(self):
        import ast
        root=Path(cli.__file__).parent
        plan=json.loads((root/'evaluations/task_manager_summary_plan.json').read_bytes())
        task=root/plan['task_path'];acceptance=root/plan['acceptance_path']
        self.assertEqual(hashlib.sha256(task.read_bytes()).hexdigest(),plan['task_sha256'])
        self.assertEqual(hashlib.sha256(acceptance.read_bytes()).hexdigest(),plan['acceptance_sha256'])
        self.assertEqual(json.loads(task.read_bytes()),{'request':plan['request'],'selections':plan['selections']})
        self.assertEqual(plan['request']['authorized_files'],{'summary.py':['read','modify'],'README.md':['read']})
        self.assertEqual(plan['selections'],[{'filename':'summary.py','start_line':6,'end_line':7}])
        self.assertEqual((plan['maximum_requests'],plan['retries'],plan['operation_budget']),(1,0,6))
        self.assertEqual(plan['model'],CODER);self.assertFalse(any(plan['authorization'].values()))
        text=(root/'pilots/task_manager/summary_baseline.py.txt').read_text()
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),plan['template']['file_hashes']['summary.py'])
        fn=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef))
        self.assertEqual((fn.name,fn.lineno,fn.end_lineno),('summarize_tasks',6,7))
        compile(ast.parse(text),'<trusted-summary-scaffold>','exec',dont_inherit=True)
        manifest=json.loads(acceptance.read_bytes());rows=manifest['vectors']
        self.assertEqual(len(rows),8);self.assertEqual(len({r['id'] for r in rows}),8)
        for row in rows:
            self.assertEqual(set(row['expected']),{'total','pending','completed'})
            self.assertTrue(all(type(v) is int and v>=0 for v in row['expected'].values()))
            flags=[r['completed'] for r in row['tasks']]
            self.assertTrue(all(type(flag) is bool for flag in flags))
            self.assertEqual(row['expected'],{'total':len(flags),'pending':flags.count(False),'completed':flags.count(True)})
        self.assertFalse(any(manifest['authorization'].values()))

    def test_historical_nested_script_import_failure_and_supported_module_command(self):
        # Trusted import-only fixture; no candidate code or services.
        root=Path(cli.__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'nested_verifier.py';path.write_text('import git_checkpoints\n')
            bad=subprocess.run([sys.executable,'-I','-B',str(path)],cwd=root,capture_output=True,text=True,timeout=15)
            self.assertNotEqual(bad.returncode,0)
            self.assertIn("No module named 'git_checkpoints'",bad.stderr)
        good=subprocess.run([sys.executable,'-B','-m','coding_review','--help'],cwd=root,
                            capture_output=True,text=True,timeout=15)
        self.assertEqual(good.returncode,0,good.stderr)
        self.assertIn('--plan-sha256',good.stdout)

    def test_historical_sandbox_temp_mismatch_fails_before_template_access(self):
        context=cli._context();job=Mock()
        with patch.object(cli.tempfile,'gettempdir',return_value='E:/different-sandbox-temp'):
            with self.assertRaises(SafetyError):cli._verify_plan({'template':{}},job,context)
        job.template.assert_not_called()

    def test_wrong_working_root_is_rejected_before_inspection(self):
        with patch.object(Path,'cwd',return_value=Path('E:/not-the-project')):
            with self.assertRaises(SafetyError):cli._context()

    def test_template_and_protected_state_mismatches_fail_closed(self):
        context=cli._context();job=Mock();job.template.return_value={'changed':'source'}
        with self.assertRaises(SafetyError):cli._verify_plan({'template':{}},job,context)
        job.template.return_value={}
        with patch.object(cli,'_source_snapshot',return_value={'changed':True}):
            with self.assertRaises(SafetyError):
                cli._verify_plan({'template':{},'protected_source_snapshots':{'E:/source':{}}},job,context)

    def test_plan_hash_permissions_command_and_task_tampering_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            task=Path(folder)/'task.json';task.write_text('{}')
            path=Path(folder)/'plan.json'
            base=plan_data(task,{},[],{'expected_model_digest':DIGEST})
            for mutate in (lambda p:None,lambda p:p.update(operation_budget=7),
                    lambda p:p.update(presentation='unsupported'),
                    lambda p:p['authorization'].update(generation=True),lambda p:p.update(command_source_sha256='0'*64),
                    lambda p:p.update(task_sha256='0'*64),lambda p:p.update(acceptance_sha256='0'*64)):
                value=copy.deepcopy(base);mutate(value);path.write_text(json.dumps(value))
                digest=hashlib.sha256(path.read_bytes()).hexdigest()
                if value==base:
                    self.assertEqual(cli._read_plan(path,digest,task,{},[],CODER,DIGEST),base)
                    with self.assertRaises(SafetyError):cli._read_plan(path,'0'*64,task,{},[],CODER,DIGEST)
                else:
                    with self.assertRaises(SafetyError):cli._read_plan(path,digest,task,{},[],CODER,DIGEST)


if __name__=='__main__':unittest.main()
