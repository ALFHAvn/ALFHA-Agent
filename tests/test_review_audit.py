"""Mocked human/model decisions, real disposable Git; no source application."""
import copy
from contextlib import nullcontext
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from unittest.mock import patch
import unittest

from git_checkpoints import SafetyError, _source_snapshot
import review_audit as audit
from tests import test_coding_workflow as fixtures
from tests import test_interactive_review as review_fixtures


class AuditTests(unittest.TestCase):
    setUp = fixtures.WorkflowTests.setUp
    tearDown = fixtures.WorkflowTests.tearDown
    request = fixtures.WorkflowTests.request
    run_mock = review_fixtures.ReviewTests.run_mock

    def report(self):
        result,_ = self.run_mock(review_fixtures.reply(review_fixtures.line(),
            review_fixtures.line('b.py',['B = 2',''],['B = 3',''])))
        return result

    def handle(self, report=None):
        report = self.report() if report is None else report
        handle = audit.open_review(report, source_repository=self.root,
                                   authorized_files=self.request()['authorized_files'])
        self.reports.append(handle.artifact_path)
        return handle

    def record(self, handle, decision='accept_for_review', **overrides):
        args = dict(displayed_digest=handle.artifact_digest,
            notes='Static review only; implementation behavior and functional tests remain unverified.',
            acknowledge_review_only=True)
        args.update(overrides)
        return handle.record(decision, **args)

    def cli(self, report, *, answer='cancel', extra=None):
        path=self.root.parent/'cli-report.json'
        path.write_text(json.dumps(report),encoding='utf-8')
        output=[]
        real_open=audit.open_review
        def capture(*args, **kwargs):
            handle=real_open(*args, **kwargs)
            self.reports.append(handle.artifact_path)
            return handle
        argv=[str(path),'--source',str(self.root),'--modify','a.py','--modify','b.py']
        with patch('resource_readiness.workload_guard',return_value=nullcontext()), \
             patch('resource_readiness.check_readiness',return_value={'ready':True}), \
             patch.object(audit,'open_review',side_effect=capture):
            code=audit.main(argv+(extra or []),input_fn=lambda _:answer,emit=output.append)
        return code,output

    def test_cli_cancel_retains_artifact_without_source_changes(self):
        report=self.report();before=_source_snapshot(self.root)
        code,output=self.cli(report)
        self.assertEqual(code,0)
        self.assertIn('Cancelled.',output[-1])
        artifact=self.reports[-1]
        self.assertTrue(artifact.exists())
        self.assertFalse((artifact.parent/'decision.json').exists())
        self.assertEqual(before,_source_snapshot(self.root))

    def test_cli_rejects_duplicate_scope_before_source_access(self):
        report=self.report()
        with patch.object(audit,'_observe',side_effect=AssertionError('must not inspect')):
            code,output=self.cli(report,extra=['--read','a.py'])
        self.assertEqual(code,2);self.assertIn('overlapping',output[-1])

    def test_cli_rejects_stale_source(self):
        report=self.report()
        (self.root/'a.py').write_text('A = 99\n')
        code,output=self.cli(report)
        self.assertEqual(code,2)
        self.assertEqual((self.root/'a.py').read_text(),'A = 99\n')

    def test_cli_resource_failure_prevents_observation(self):
        report=self.report();path=self.root.parent/'cli-report.json'
        path.write_text(json.dumps(report))
        with patch('resource_readiness.workload_guard',return_value=nullcontext()), \
             patch('resource_readiness.check_readiness',return_value={'ready':False}), \
             patch.object(audit,'_observe',side_effect=AssertionError('must not inspect')):
            self.assertEqual(audit.main([str(path),'--source',str(self.root),
                '--modify','a.py','--modify','b.py'],emit=lambda _:None),2)

    def test_acceptance_binds_exact_artifact_without_any_permissions(self):
        before=_source_snapshot(self.root)
        handle=self.handle()
        manifest=handle.view()
        event=self.record(handle)
        self.assertEqual(event['decision'],'accept_for_review')
        self.assertEqual(event['artifact_sha256'],handle.artifact_digest)
        self.assertEqual(event['review_report_sha256'],manifest['review_report_sha256'])
        self.assertFalse(event['application_authorized']);self.assertFalse(event['execution_authorized'])
        self.assertFalse(event['resumable'])
        self.assertEqual(json.loads((handle.artifact_path.parent/'decision.json').read_bytes()),event)
        self.assertEqual(before,_source_snapshot(self.root))
        self.assertFalse(hasattr(handle,'apply'));self.assertFalse(hasattr(handle,'resume'))

    def test_rejection_is_retained_and_replay_is_rejected(self):
        handle=self.handle();event=self.record(handle,'reject')
        with self.assertRaisesRegex(SafetyError,'consumed'):self.record(handle)
        with self.assertRaises(SafetyError):
            audit.open_review(event,source_repository=self.root,authorized_files=self.request()['authorized_files'])
        saved=handle.artifact_path.parent/'decision.json'
        self.assertEqual(json.loads(saved.read_bytes()),event)
        another=self.handle()
        self.assertNotEqual(another.artifact_digest,handle.artifact_digest)
        with self.assertRaises(SafetyError):
            self.record(another,displayed_digest=handle.artifact_digest)

    def test_tampered_artifact_and_wrong_digest_cannot_record(self):
        handle=self.handle()
        text=handle.artifact_path.read_text();handle.artifact_path.write_text(text+' ')
        with self.assertRaisesRegex(SafetyError,'changed'):self.record(handle)
        self.assertFalse((handle.artifact_path.parent/'decision.json').exists())
        handle=self.handle()
        with self.assertRaisesRegex(SafetyError,'digest'):self.record(handle,displayed_digest='0'*64)
        with self.assertRaisesRegex(SafetyError,'consumed'):self.record(handle)

    def test_stale_source_and_untracked_user_changes_prevent_decision(self):
        handle=self.handle()
        (self.root/'user-notes.txt').write_text('User work must survive')
        with self.assertRaisesRegex(SafetyError,'changed'):self.record(handle)
        self.assertEqual((self.root/'user-notes.txt').read_text(),'User work must survive')
        self.assertEqual((self.root/'a.py').read_text(),'A = 1\n')
        self.assertFalse((handle.artifact_path.parent/'decision.json').exists())

    def test_snapshot_hash_and_explicit_scope_checks_fail_closed(self):
        report=self.report()
        for key,value in (('starting_source_snapshot',{}),('candidate_hashes',{})):
            bad=copy.deepcopy(report);bad[key]=value
            with self.assertRaises(SafetyError):self.handle(bad)
        with self.assertRaises(SafetyError):
            audit.open_review(report,source_repository=self.root,
                              authorized_files={'a.py':['read','modify']})
        with patch.object(audit,'_observe',side_effect=AssertionError('No source read')):
            with self.assertRaises(SafetyError):
                audit.open_review(report,source_repository=self.root/'missing',
                                  authorized_files=self.request()['authorized_files'])
        bad=copy.deepcopy(report)
        bad['request']['authorized_files']['a.py']=['modify']
        with patch.object(audit,'_observe',side_effect=AssertionError('No implicit read permission')):
            with self.assertRaises(SafetyError):
                audit.open_review(bad,source_repository=self.root,
                                  authorized_files=bad['request']['authorized_files'])

    def test_prompt_cancellation_and_eof_cannot_be_replayed(self):
        for answer in ('cancel',None):
            handle=self.handle();before=_source_snapshot(self.root)
            def response(_):
                if answer is None:raise EOFError()
                return answer
            self.assertIsNone(handle.prompt(response,lambda _:None))
            with self.assertRaisesRegex(SafetyError,'consumed'):self.record(handle)
            self.assertFalse((handle.artifact_path.parent/'decision.json').exists())
            self.assertEqual(before,_source_snapshot(self.root))

    def test_mocked_human_prompt_requires_exact_digest_and_acknowledgement(self):
        report=self.report();report['raw_response']={'message':{'thinking':'RAW REASONING NOT FOR PROMPT'}}
        handle=self.handle(report);display=[]
        answers=iter(['reject '+handle.artifact_digest,'Needs implementation repair; no execution performed.','review-only'])
        event=handle.prompt(lambda _:next(answers),display.append)
        self.assertEqual(event['decision'],'reject')
        self.assertTrue(any('AUDIT ONLY' in value for value in display))
        self.assertTrue(any(handle.artifact_digest in value for value in display))
        self.assertTrue(any('final_files' in value and 'combined_diff' in value for value in display))
        self.assertFalse(any('RAW REASONING NOT FOR PROMPT' in value for value in display))
        handle=self.handle()
        with self.assertRaises(SafetyError):self.record(handle,acknowledge_review_only=False)
        self.assertFalse((handle.artifact_path.parent/'decision.json').exists())

    def test_existing_or_failed_event_never_overwritten_and_handle_consumed(self):
        handle=self.handle();path=handle.artifact_path.parent/'decision.json'
        path.write_text('preserved prior partial evidence')
        with self.assertRaises(FileExistsError):self.record(handle)
        self.assertEqual(path.read_text(),'preserved prior partial evidence')
        with self.assertRaisesRegex(SafetyError,'consumed'):self.record(handle)
        handle=self.handle()
        with patch.object(audit.os,'fsync',side_effect=OSError('controlled persistence failure')):
            with self.assertRaises(OSError):self.record(handle)
        with self.assertRaisesRegex(SafetyError,'consumed'):self.record(handle)

    def test_input_mutation_cannot_change_displayed_artifact(self):
        report=self.report();handle=self.handle(report)
        report['final_files']['a.py']='A = 999\n'
        event=self.record(handle,'reject')
        self.assertNotEqual(handle.view()['review_report']['final_files']['a.py'],report['final_files']['a.py'])
        self.assertEqual(event['artifact_sha256'],handle.artifact_digest)

    def test_audit_storage_cannot_be_created_inside_source(self):
        report=self.report();before=_source_snapshot(self.root)
        with patch.object(audit.tempfile,'gettempdir',return_value=str(self.root)):
            with self.assertRaisesRegex(SafetyError,'outside'):
                self.handle(report)
        self.assertEqual(before,_source_snapshot(self.root))
        self.assertEqual(list(self.root.glob('alfha-review-audit-*')),[])

    def test_incomplete_artifact_can_be_rejected_not_accepted(self):
        report=self.report();report['ready_for_human_review']=False
        report['errors']=['Controlled incomplete validation evidence']
        handle=self.handle(report)
        with self.assertRaisesRegex(SafetyError,'incomplete'):self.record(handle)
        handle=self.handle(report)
        self.assertEqual(self.record(handle,'reject')['decision'],'reject')

    def test_ownership_change_prevents_record(self):
        handle=self.handle()
        (handle.artifact_path.parent/'ownership.txt').write_text('changed ownership')
        with self.assertRaisesRegex(SafetyError,'ownership'):self.record(handle)
        self.assertFalse((handle.artifact_path.parent/'decision.json').exists())

    def test_competing_calls_on_one_handle_produce_only_one_event(self):
        handle=self.handle()
        def attempt():
            try:return self.record(handle,'reject')
            except SafetyError:return None
        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes=list(executor.map(lambda _:attempt(),range(2)))
        self.assertEqual(sum(value is not None for value in outcomes),1)
        self.assertTrue((handle.artifact_path.parent/'decision.json').is_file())
