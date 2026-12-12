"""Offline resolver tests; candidate strings never execute; Git fixtures disposable."""
import copy
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from git_checkpoints import SafetyError, _source_snapshot
from multi_file_tasks import MultiFileTask
from proposal_protocol import envelope
from selected_regions import prepare_regions, RegionSession
from tests import test_coding_workflow as fixtures


def request():
    return {'description': 'Update A and B', 'source_repository': str(Path.cwd()),
        'authorized_files': {'a.py': ['read', 'modify'], 'b.py': ['read', 'modify']},
        'validation_requirements': {'static': True, 'docker_execution': False}}


def selections():
    return [{'filename': n, 'start_line': 1, 'end_line': 1} for n in ('a.py', 'b.py')]


class RegionTests(unittest.TestCase):
    def test_bad_line_reports_authorized_region_and_rejects_entire_batch(self):
        session=self.session();doc=self.document(session);before=copy.deepcopy(self.contents)
        rid=doc['changes'][1]['region_id']
        doc['changes'][1]['new_lines']=['B = "first\nsecond\nthird"']
        with patch('builtins.open',side_effect=AssertionError('No file access')):
            with self.assertRaisesRegex(SafetyError,'b.py lines 1-1'):
                self.resolve(session,doc)
        event=session.report();diagnostic=event['diagnostic']
        self.assertEqual(diagnostic['code'],'invalid_line_array')
        self.assertEqual((diagnostic['filename'],diagnostic['region_id']),('b.py',rid))
        self.assertEqual((diagnostic['element_index'],diagnostic['lf_count']),(0,2))
        self.assertFalse(diagnostic['batch_applied'])
        self.assertFalse(event['staging_performed'])
        self.assertEqual(event['budget_used'],2)
        self.assertEqual(self.contents,before)
        self.assertNotIn('first',diagnostic['message'])
        with self.assertRaises(SafetyError):self.resolve(session,doc)

    def setUp(self):
        self.request = request()
        self.contents = {'a.py': 'A = 1\n', 'b.py': 'B = 2\n'}
        self.snapshot = {'head': 'offline-fixture', 'dirty': [], 'untracked': []}

    def session(self, contents=None, selected=None):
        return prepare_regions(self.request, self.contents if contents is None else contents,
                               self.snapshot, selections() if selected is None else selected)

    def document(self, session):
        return {'version': 3, 'changes': [{'operation': 'replace_region', 'region_id': region_id,
            'new_lines': ['A = 3' if region['filename'] == 'a.py' else 'B = 4']}
            for region_id, region in session.view()['regions'].items()]}

    def resolve(self, session, document=None, **kwargs):
        return session.resolve(json.dumps(self.document(session) if document is None else document),
            current_contents=kwargs.get('contents', self.contents),
            current_snapshot=kwargs.get('snapshot', self.snapshot))

    def test_two_file_resolution_is_data_only_and_one_use(self):
        session = self.session(); before = copy.deepcopy(self.contents)
        with patch('builtins.open', side_effect=AssertionError('No filesystem access')):
            self.assertEqual(self.resolve(session), {'a.py': 'A = 3\n', 'b.py': 'B = 4\n'})
        event = session.report()
        self.assertEqual(event['budget_used'], 2)
        self.assertFalse(event['staging_performed'])
        self.assertFalse(event['application_authorized'])
        self.assertFalse(event['execution_authorized'])
        self.assertFalse(event['task_complete'])
        self.assertEqual(self.contents, before)
        with self.assertRaises(SafetyError): self.resolve(session)

    def test_unchanged_region_feedback_is_specific_atomic_and_not_a_retry_grant(self):
        session=self.session();doc=self.document(session);before=copy.deepcopy(self.contents)
        # First edit is valid; second is a no-op. Neither may be returned or applied.
        rid=doc['changes'][1]['region_id']
        doc['changes'][1]['new_lines']=session.view()['regions'][rid]['old_lines']
        with patch('builtins.open',side_effect=AssertionError('No file access')):
            with self.assertRaisesRegex(SafetyError,'exactly reproduces the selected source'):
                self.resolve(session,doc)
        event=session.report();diagnostic=event['diagnostic']
        self.assertEqual(diagnostic['code'],'unchanged_region')
        self.assertEqual((diagnostic['filename'],diagnostic['start_line'],diagnostic['end_line']),('b.py',1,1))
        self.assertEqual(diagnostic['region_id'],rid)
        self.assertFalse(diagnostic['batch_applied'])
        self.assertIn('only if the task authorizes',diagnostic['message'])
        self.assertNotIn('B = 2',diagnostic['message'])
        self.assertEqual(event['budget_used'],2)
        self.assertTrue(event['consumed'])
        self.assertFalse(event['staging_performed'])
        self.assertFalse(event['application_authorized'])
        self.assertFalse(event['execution_authorized'])
        self.assertEqual(self.contents,before)
        diagnostic['code']='forged'
        self.assertEqual(session.report()['diagnostic']['code'],'unchanged_region')
        with self.assertRaises(SafetyError):self.resolve(session,doc)

    def test_noop_diagnostics_do_not_override_malformed_arrays_or_unknown_regions(self):
        for lines in ([True],['A = 1\n'],['A = 1\r']):
            session=self.session();doc=self.document(session);doc['changes'][0]['new_lines']=lines
            with self.assertRaisesRegex(SafetyError,'array of strings without CR or LF'):
                self.resolve(session,doc)
            self.assertEqual(session.report()['diagnostic']['code'],'invalid_line_array')
        session=self.session();doc=self.document(session)
        doc['changes'][0].update(region_id='unauthorized',new_lines=['A = 1'])
        with self.assertRaisesRegex(SafetyError,'Unknown, repeated or cross-session'):
            self.resolve(session,doc)
        self.assertNotIn('diagnostic',session.report())

    def test_ranges_preserve_prefix_suffix_blanks_and_literal_escapes(self):
        self.contents['a.py'] = '# prefix\nA = 1\n\n# suffix\n'
        selected = selections(); selected[0].update(start_line=2, end_line=2)
        session = self.session(selected=selected); doc = self.document(session)
        doc['changes'][0]['new_lines'] = ['A = "literal\\n"', '']
        self.assertEqual(self.resolve(session, doc)['a.py'], '# prefix\nA = "literal\\n"\n\n\n# suffix\n')

    def test_full_file_trailing_newline_and_empty_replacement(self):
        selected = selections(); selected[0]['end_line'] = 2
        session = self.session(selected=selected); doc = self.document(session)
        doc['changes'][0]['new_lines'] = ['A = 3', '']
        self.assertEqual(self.resolve(session, doc)['a.py'], 'A = 3\n')
        session = self.session(); doc = self.document(session)
        doc['changes'][0]['new_lines'] = []
        self.assertEqual(self.resolve(session, doc)['a.py'], '\n')

    def test_unicode_prefix_offsets_and_crlf_are_not_normalized(self):
        self.contents['a.py'] = '# café\nA = 1\n'
        selected = selections(); selected[0].update(start_line=2, end_line=2)
        session = self.session(selected=selected)
        self.assertEqual(self.resolve(session)['a.py'], '# café\nA = 3\n')
        self.contents['a.py'] = 'A = 1\r\n'
        with self.assertRaises(SafetyError): self.session()

    def test_bounded_contents_and_replacement_size(self):
        with patch('selected_regions.MAX_FILE_BYTES', 3):
            with self.assertRaises(SafetyError): self.session()
        session = self.session(); doc = self.document(session)
        doc['changes'][0]['new_lines'] = ['too long']
        with patch('proposal_protocol.MAX_FILE_BYTES', 4):
            with self.assertRaises(SafetyError): self.resolve(session, doc)

    def test_ambiguous_empty_boolean_and_out_of_bounds_ranges(self):
        for start, end in ((True, 1), (0, 1), (2, 1), (1, 99)):
            selected = selections(); selected[0].update(start_line=start, end_line=end)
            with self.assertRaises(SafetyError): self.session(selected=selected)
        for text in ('A = 1\nA = 1\n', '\n'):
            with self.assertRaises(SafetyError): self.session(contents={**self.contents, 'a.py': text})

    def test_unauthorized_read_only_traversal_and_duplicate_files(self):
        for filename in ('outside.py', '../a.py', 'b.py'):
            selected = selections(); selected[0]['filename'] = filename
            with self.assertRaises(SafetyError): self.session(selected=selected)
        self.request['authorized_files']['a.py'] = ['read']
        with self.assertRaises(SafetyError): self.session()

    def test_missing_required_selection_and_unsafe_request(self):
        with self.assertRaises(SafetyError): self.session(selected=selections()[:1])
        self.request['authorized_files']['../escape.py'] = ['read']
        with self.assertRaises(SafetyError): self.session()

    def test_unknown_cross_session_duplicate_and_extra_fields(self):
        for mode in ('unknown', 'cross', 'duplicate', 'filename'):
            session = self.session(); doc = self.document(session)
            if mode == 'unknown': doc['changes'][0]['region_id'] = 'invented'
            if mode == 'cross': doc = self.document(self.session())
            if mode == 'duplicate': doc['changes'][1] = copy.deepcopy(doc['changes'][0])
            if mode == 'filename': doc['changes'][0]['filename'] = 'a.py'
            with self.assertRaises(SafetyError): self.resolve(session, doc)
            self.assertTrue(session.report()['consumed'])

    def test_malformed_duplicate_keys_legacy_and_budget_exhaustion(self):
        for text in ('{', '{"version":3,"version":3,"changes":[]}',
                     '{"version":2,"changes":[]}', '[]'):
            session = self.session()
            with self.assertRaises(SafetyError):
                session.resolve(text, current_contents=self.contents, current_snapshot=self.snapshot)
            self.assertEqual(session.report()['budget_used'], 1)
        session = self.session(); doc = self.document(session)
        doc['changes'] *= 4
        with self.assertRaises(SafetyError): self.resolve(session, doc)
        self.assertEqual(session.report()['budget_used'], 6)

    def test_invalid_arrays_and_no_op_atomically_return_no_contents(self):
        for lines in ([True], ['bad\nline'], ['bad\rline'], ['A = 1']):
            session = self.session(); doc = self.document(session)
            doc['changes'][0]['new_lines'] = lines
            with self.assertRaises(SafetyError): self.resolve(session, doc)
            self.assertEqual(session.report()['status'], 'rejected')
            self.assertNotIn('resolved_paths', session.report())

    def test_source_context_changes_and_tampered_manifest_fail_closed(self):
        for kwargs in ({'contents': {**self.contents, 'b.py': 'B = 99\n'}},
                       {'snapshot': {**self.snapshot, 'untracked': ['note.txt']}}):
            session = self.session()
            with self.assertRaises(SafetyError): self.resolve(session, **kwargs)
        session = self.session()
        next(iter(session._manifest['regions'].values()))['offset'] = 99
        with self.assertRaises(SafetyError): self.resolve(session, {})

    def test_input_and_view_copies_do_not_change_binding(self):
        session = self.session(); view = session.view()
        view['regions'].clear()
        self.assertEqual(len(self.resolve(session)), 2)

    def test_cancel_and_saved_data_cannot_resume(self):
        session = self.session(); saved = session.view(); session.cancel()
        with self.assertRaises(SafetyError): self.resolve(session)
        with self.assertRaises(SafetyError): RegionSession(None, saved, self.contents)
        with self.assertRaises(SafetyError): envelope(json.dumps({'version': 3, 'changes': []}), allow_line_arrays=True)

    def test_concurrent_resolution_only_one_succeeds(self):
        session = self.session(); doc = self.document(session)
        def attempt(_):
            try: return self.resolve(session, doc)
            except SafetyError: return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(value is not None for value in pool.map(attempt, range(2))), 1)

    def test_partial_required_file_resolution_reports_incomplete(self):
        session = self.session(); doc = self.document(session)
        doc['changes'] = doc['changes'][:1]
        self.resolve(session, doc)
        self.assertEqual(session.report()['missing_required_changes'], ['b.py'])


class RegionGitTests(unittest.TestCase):
    setUp = fixtures.WorkflowTests.setUp
    tearDown = fixtures.WorkflowTests.tearDown
    request = fixtures.WorkflowTests.request

    def prepare(self, task):
        contents = {name: task.read_text(name) for name in ('a.py', 'b.py')}
        session = prepare_regions(self.request(), contents, task.starting_snapshot, selections())
        doc = {'version': 3, 'changes': [{'operation': 'replace_region', 'region_id': region_id,
               'new_lines': ['A = 3' if region['filename'] == 'a.py' else 'B = 4']}
               for region_id, region in session.view()['regions'].items()]}
        return session, doc, contents

    def test_two_file_resolved_data_staged_in_owned_fixture_only(self):
        before = _source_snapshot(self.root)
        task = MultiFileTask.prepare(self.root, ['a.py', 'b.py'])
        with task:
            session, doc, contents = self.prepare(task)
            resolved = session.resolve(json.dumps(doc), current_contents=contents,
                                       current_snapshot=_source_snapshot(self.root))
            for name, text in resolved.items(): task.write_text(name, text)
            self.assertTrue(task.validate()['passed'])
            self.assertIn('+A = 3', task.inspect()['diff'])
            self.assertIn('+B = 4', task.inspect()['diff'])
        self.assertEqual(task.state, 'discarded')
        self.assertEqual(_source_snapshot(self.root), before)

    def test_interruption_after_partial_temporary_write_is_discarded(self):
        before = _source_snapshot(self.root); task = MultiFileTask.prepare(self.root, ['a.py', 'b.py'])
        with self.assertRaises(RuntimeError):
            with task:
                session, doc, contents = self.prepare(task)
                data = session.resolve(json.dumps(doc), current_contents=contents,
                                       current_snapshot=_source_snapshot(self.root))
                task.write_text('a.py', data['a.py'])
                raise RuntimeError('Controlled interruption before second temporary write')
        self.assertEqual(task.state, 'discarded')
        self.assertEqual(_source_snapshot(self.root), before)

    def test_external_user_change_rejected_and_preserved(self):
        task = MultiFileTask.prepare(self.root, ['a.py', 'b.py'])
        with task:
            session, doc, contents = self.prepare(task)
            (self.root/'user-note.txt').write_text('Keep my work')
            with self.assertRaises(SafetyError):
                session.resolve(json.dumps(doc), current_contents=contents,
                                current_snapshot=_source_snapshot(self.root))
        self.assertEqual((self.root/'user-note.txt').read_text(), 'Keep my work')
        self.assertEqual((self.root/'a.py').read_text(), 'A = 1\n')
        self.assertEqual(task.state, 'discarded')

    def test_static_validation_failure_does_not_touch_source(self):
        before = _source_snapshot(self.root); task = MultiFileTask.prepare(self.root, ['a.py', 'b.py'])
        with task:
            session, doc, contents = self.prepare(task)
            doc['changes'][0]['new_lines'] = ['def broken(']
            data = session.resolve(json.dumps(doc), current_contents=contents,
                                   current_snapshot=_source_snapshot(self.root))
            for name, text in data.items(): task.write_text(name, text)
            self.assertFalse(task.validate()['passed'])
        self.assertEqual(task.state, 'discarded')
        self.assertEqual(_source_snapshot(self.root), before)


if __name__ == '__main__': unittest.main()
