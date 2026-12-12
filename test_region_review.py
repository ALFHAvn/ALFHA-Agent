"""Real disposable Git + supplied fixture proposals, never live generation."""
from contextlib import nullcontext
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from git_checkpoints import SafetyError, _source_snapshot
from multi_file_tasks import MultiFileTask
import region_review as review
from tests import test_coding_workflow as fixtures


class OfflineAdapterTests(unittest.TestCase):
    def test_noop_feedback_survives_report_without_edits_or_source_changes(self):
        before=_source_snapshot(self.root);handle=self.open();doc=self.document(handle)
        rid=doc['changes'][0]['region_id']
        doc['changes'][0]['new_lines']=handle.preview()['regions'][rid]['old_lines']
        result=handle.stage(json.dumps(doc))
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['resolution']['diagnostic']['code'],'unchanged_region')
        self.assertIn('requested correction remains unimplemented',' '.join(result['errors']))
        self.assertEqual(result['applied_temporary_paths'],[])
        self.assertEqual(result['combined_diff'],'')
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(result['consumed'])
        self.assertEqual(_source_snapshot(self.root),before)
        saved=json.loads(handle.report_path.read_bytes())
        self.assertEqual(saved['resolution']['diagnostic'],result['resolution']['diagnostic'])

    request = fixtures.WorkflowTests.request
    tearDown = fixtures.WorkflowTests.tearDown

    def setUp(self):
        fixtures.WorkflowTests.setUp(self)
        for name, value in (('workload_guard', lambda _: nullcontext()),
                            ('check_readiness', lambda _: {'ready': True, 'errors': []})):
            mock = patch.object(review, name, side_effect=value)
            mock.start(); self.addCleanup(mock.stop)

    def open(self):
        handle = review.open_region_review(self.request(),
            [{'filename': n, 'start_line': 1, 'end_line': 1} for n in ('a.py', 'b.py')])
        self.reports.append(handle.report_path)
        return handle

    def document(self, handle):
        return {'version':3,'changes':[{'operation':'replace_region','region_id':region_id,
            'new_lines':['A = 3' if region['filename']=='a.py' else 'B = 4']}
            for region_id, region in handle.report()['region_manifest']['regions'].items()]}

    def test_guarded_two_file_review_and_saved_report(self):
        before = _source_snapshot(self.root); handle = self.open()
        result = handle.stage(json.dumps(self.document(handle)))
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['status'], 'offline_review_ready')
        self.assertEqual(result['budget_used'], 2)
        self.assertEqual(result['model_requests'], 0)
        self.assertEqual(result['candidate_execution'], 'disabled')
        self.assertFalse(result['source_application'])
        self.assertEqual(set(result['applied_temporary_paths']), {'a.py','b.py'})
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual(_source_snapshot(self.root), before)
        self.assertEqual(result, json.loads(handle.report_path.read_bytes()))
        self.assertFalse(hasattr(handle,'apply')); self.assertFalse(hasattr(handle,'resume'))

    def test_invalid_second_change_is_atomic(self):
        handle = self.open(); doc = self.document(handle)
        doc['changes'][1]['filename'] = 'outside.py'
        result = handle.stage(json.dumps(doc))
        self.assertEqual(result['applied_temporary_paths'], [])
        self.assertEqual(result['budget_used'], 2)
        self.assertFalse(result['ready_for_human_review'])
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual(result['combined_diff'], '')

    def test_external_user_change_is_preserved_and_rejected(self):
        handle = self.open(); (self.root/'note.txt').write_text('Keep')
        result = handle.stage(json.dumps(self.document(handle)))
        self.assertEqual(result['applied_temporary_paths'], [])
        self.assertFalse(result['source_unchanged'])
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual((self.root/'note.txt').read_text(), 'Keep')

    def test_interrupted_partial_write_retains_diff_and_discards(self):
        handle = self.open(); original = MultiFileTask.write_text
        def interrupted(task, name, text):
            if name == 'b.py': raise KeyboardInterrupt()
            return original(task, name, text)
        with patch.object(MultiFileTask,'write_text', interrupted):
            result = handle.stage(json.dumps(self.document(handle)))
        self.assertEqual(result['status'], 'interrupted')
        self.assertEqual(result['applied_temporary_paths'], ['a.py'])
        self.assertIn('+A = 3', result['combined_diff'])
        self.assertTrue(result['workspace_discarded'])
        self.assertTrue(result['source_unchanged'])
        self.assertFalse(result['ready_for_human_review'])

    def test_failed_static_validation_and_missing_required_change(self):
        handle = self.open(); doc = self.document(handle)
        doc['changes'][0]['new_lines'] = ['def broken(']
        result = handle.stage(json.dumps(doc))
        self.assertFalse(result['validation']['passed'])
        self.assertFalse(result['ready_for_human_review'])
        handle = self.open(); doc = self.document(handle); doc['changes'] = doc['changes'][:1]
        result = handle.stage(json.dumps(doc))
        self.assertEqual(result['status'], 'offline_review_incomplete')
        self.assertEqual(result['missing_required_changes'], ['b.py'])
        self.assertFalse(result['ready_for_human_review'])

    def test_preparation_readiness_or_scope_failure_precedes_source_inspection(self):
        with patch.object(review,'check_readiness',return_value={'ready':False}), \
             patch.object(review,'_observe',side_effect=AssertionError('No inspection')):
            with self.assertRaises(SafetyError): self.open()
        req=self.request();req['authorized_files']['../escape.py']=['read']
        with patch.object(review,'_observe',side_effect=AssertionError('No inspection')):
            with self.assertRaises(SafetyError): review.open_region_review(req, [])

    def test_staging_readiness_failure_consumes_without_new_workspace(self):
        handle = self.open()
        with patch.object(review,'check_readiness',return_value={'ready':False}), \
             patch.object(review.MultiFileTask,'prepare',side_effect=AssertionError('No staging')):
            result = handle.stage(json.dumps(self.document(handle)))
        self.assertFalse(result['ready_for_human_review'])
        self.assertIsNone(result['source_unchanged'])
        self.assertTrue(result['consumed'])
        self.assertTrue(result['resolution']['consumed'])
        with self.assertRaises(SafetyError): handle.stage('{}')

    def test_cancel_and_copy_cannot_restore_authority(self):
        handle = self.open(); report = handle.report(); report['region_manifest']['regions'].clear()
        self.assertTrue(handle.report()['region_manifest']['regions'])
        result = handle.cancel()
        self.assertEqual(result['status'], 'cancelled')
        with self.assertRaises(SafetyError): handle.stage('{}')
        with self.assertRaises(SafetyError): review.OfflineRegionReview(None, None, None, None, None, None)

    def test_checkpoint_failure_still_discards_and_cannot_replay(self):
        handle = self.open(); real_save = handle._save
        def fail_after_write():
            if handle.report()['applied_temporary_paths']:
                raise OSError('Controlled checkpoint failure')
            return real_save()
        with patch.object(handle,'_save',side_effect=fail_after_write):
            with self.assertRaises(OSError): handle.stage(json.dumps(self.document(handle)))
        self.assertTrue(handle.report()['workspace_discarded'])
        self.assertTrue(handle.report()['source_unchanged'])
        self.assertFalse(handle.report()['ready_for_human_review'])
        with self.assertRaises(SafetyError): handle.stage('{}')

    def test_evidence_tamper_does_not_overwrite_or_stage(self):
        handle = self.open(); handle.report_path.write_text('tampered')
        with self.assertRaises(SafetyError): handle.stage(json.dumps(self.document(handle)))
        self.assertEqual(handle.report_path.read_text(), 'tampered')
        self.assertEqual(handle.report()['applied_temporary_paths'], [])
        self.assertTrue(handle.report()['consumed'])

    def test_missing_final_source_evidence_never_passes(self):
        handle = self.open()
        with patch.object(review,'_observe',side_effect=OSError('Controlled unavailable final evidence')):
            result = handle.stage(json.dumps(self.document(handle)))
        self.assertFalse(result['ready_for_human_review'])
        self.assertIsNone(result['source_unchanged'])
        self.assertTrue(result['workspace_discarded'])

    def test_unknown_cleanup_status_never_passes(self):
        handle = self.open(); original = MultiFileTask.discard
        def unverified(task):
            changed = task.state in ('staging','validated')
            original(task)
            if changed:
                # Cleanup happened, but simulate unavailable confirmation.
                task.state = 'cleanup_unverified'
        with patch.object(MultiFileTask,'discard',unverified):
            result = handle.stage(json.dumps(self.document(handle)))
        self.assertFalse(result['workspace_discarded'])
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['status'], 'rejected')

    def test_source_change_after_first_write_stops_before_second(self):
        handle = self.open(); original = MultiFileTask.write_text
        def change_source(task, name, text):
            result = original(task, name, text)
            if name == 'a.py': (self.root/'external.txt').write_text('Preserve')
            return result
        with patch.object(MultiFileTask,'write_text',change_source):
            result = handle.stage(json.dumps(self.document(handle)))
        self.assertEqual(result['applied_temporary_paths'], ['a.py'])
        self.assertFalse(result['ready_for_human_review'])
        self.assertFalse(result['source_unchanged'])
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual((self.root/'external.txt').read_text(), 'Preserve')

    def test_oversize_callable_or_native_envelope_not_accepted(self):
        for response in ('x' * 65537, lambda: 'not allowed', '{"version":3,"changes":[]}'):
            handle = self.open(); result = handle.stage(response)
            self.assertFalse(result['ready_for_human_review'])
            self.assertEqual(result['applied_temporary_paths'], [])
            self.assertEqual(result['budget_used'], 1)


class OfflinePromptTests(unittest.TestCase):
    setUp = OfflineAdapterTests.setUp
    tearDown = OfflineAdapterTests.tearDown
    request = OfflineAdapterTests.request
    open = OfflineAdapterTests.open
    document = OfflineAdapterTests.document

    def supplied_file(self, handle, data=None):
        path = handle.report_path.parent/'supplied.json'
        path.write_bytes(json.dumps(self.document(handle)).encode() if data is None else data)
        return path

    def test_preview_digest_confirmation_stages_one_supplied_file(self):
        handle = self.open(); preview = handle.preview(); output = []
        path = self.supplied_file(handle)
        answers = iter(['stage-offline '+preview['manifest_sha256'],str(path)])
        result = handle.prompt(input_fn=lambda _:next(answers),emit=output.append)
        self.assertTrue(result['ready_for_human_review'])
        self.assertIn('"old_lines"',output[1])
        self.assertIn('"start_line": 1',output[1])
        self.assertIn('"authorized_files"',output[1])
        self.assertEqual(result['owner_confirmation']['manifest_sha256'],preview['manifest_sha256'])
        self.assertEqual(result['model_requests'],0)
        self.assertEqual(result['supplied_proposal_path'],str(path))
        with self.assertRaises(SafetyError): handle.preview()

    def test_cancel_and_eof_consume_without_staging(self):
        for answer in ('cancel',EOFError(),KeyboardInterrupt()):
            handle = self.open()
            def response(_):
                if isinstance(answer,BaseException): raise answer
                return answer
            with patch.object(handle,'stage',side_effect=AssertionError('No staging')):
                result = handle.prompt(input_fn=response,emit=lambda _:None)
            self.assertEqual(result['status'],'cancelled')
            self.assertEqual(result['applied_temporary_paths'],[])
            self.assertTrue(result['consumed'])

    def test_wrong_digest_cannot_read_proposal_or_stage(self):
        handle = self.open()
        with patch.object(handle,'stage',side_effect=AssertionError('No staging')):
            result = handle.prompt(input_fn=lambda _:'stage-offline wrong',emit=lambda _:None)
        self.assertEqual(result['status'],'rejected')
        self.assertNotIn('supplied_proposal_path',result)
        self.assertNotIn('raw_response',result)

    def test_bounded_regular_utf8_proposal_file_only(self):
        for data in (b'x'*65537,b'\xff'):
            handle = self.open(); path = self.supplied_file(handle,data)
            answers = iter(['stage-offline '+handle.preview()['manifest_sha256'],str(path)])
            with patch.object(handle,'stage',side_effect=AssertionError('No staging')):
                result = handle.prompt(input_fn=lambda _:next(answers),emit=lambda _:None)
            self.assertEqual(result['status'],'rejected')
        handle = self.open()
        answers = iter(['stage-offline '+handle.preview()['manifest_sha256'],str(handle.report_path.parent)])
        result = handle.prompt(input_fn=lambda _:next(answers),emit=lambda _:None)
        self.assertEqual(result['status'],'rejected')

    def test_source_change_after_preview_still_rejected(self):
        handle = self.open(); path = self.supplied_file(handle)
        answer = iter(['stage-offline '+handle.preview()['manifest_sha256'],str(path)])
        (self.root/'note.txt').write_text('Keep')
        result = handle.prompt(input_fn=lambda _:next(answer),emit=lambda _:None)
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['applied_temporary_paths'],[])
        self.assertEqual((self.root/'note.txt').read_text(),'Keep')

    def test_preview_escapes_task_controls(self):
        req = self.request(); req['description'] = 'Review\x1b[2Jcarefully'
        handle = review.open_region_review(req,[{'filename':n,'start_line':1,'end_line':1} for n in ('a.py','b.py')])
        self.reports.append(handle.report_path);output=[]
        handle.prompt(input_fn=lambda _:'cancel',emit=output.append)
        self.assertNotIn('\x1b',''.join(output))
        self.assertIn('\\u001b',''.join(output))

    def test_cli_explicit_selection_cancel_preserves_source(self):
        before = _source_snapshot(self.root); original = review.open_region_review
        def capture(*args,**kwargs):
            handle = original(*args,**kwargs);self.reports.append(handle.report_path);return handle
        answers = iter([str(self.root),'Update A','a.py','1 1','b.py','1 1','','','cancel'])
        output=[]
        with patch.object(review,'open_region_review',side_effect=capture):
            self.assertEqual(review.main([],input_fn=lambda _:next(answers),emit=output.append),0)
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(any('Retained report:' in line for line in output))

    def test_cli_help_and_unsupported_flags_never_inspect(self):
        with patch.object(review,'open_region_review',side_effect=AssertionError('No inspection')):
            for args,code in ((['--help'],0),(['--generate'],2),(['--apply'],2),(['--execute'],2)):
                with self.assertRaises(SystemExit) as stopped:
                    review.main(args,input_fn=lambda _:None,emit=lambda _:None)
                self.assertEqual(stopped.exception.code,code)

    def test_cli_invalid_ranges_or_duplicate_scope_never_inspect(self):
        for values in ([str(self.root),'Update A','a.py','true 1'],
                       [str(self.root),'Update A','a.py','1 1','a.py']):
            answers=iter(values)
            with patch.object(review,'open_region_review',side_effect=AssertionError('No inspection')):
                self.assertEqual(review.main([],input_fn=lambda _:next(answers),emit=lambda _:None),2)


if __name__ == '__main__': unittest.main()
