"""Requirements are data, never permissions or execution instructions."""
from contextlib import nullcontext
import copy
import io
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import mock_open, patch

from coding_plan import inspect_function_ranges, main, prepare_function_task, prepare_plan, review_plan
from git_checkpoints import SafetyError, _git, _source_snapshot


def document():
    return {'request': {'description': 'Persist task completion',
                       'source_repository': 'E:/explicit/project',
                       'authorized_files': {'storage.py': ['read', 'modify'], 'main.py': ['read']},
                       'validation_requirements': {'static': True, 'docker_execution': False}},
            'requirements': [{'id': 'persist', 'description': 'Save completion without changing other tasks',
                              'files': ['storage.py'], 'verification': ['static_review', 'functional_test']}]}


class CodingPlanTests(unittest.TestCase):
    def report(self):
        return {'request': document()['request'],
                'final_files': {'storage.py': 'changed', 'main.py': 'same'},
                'inspected_files': {'storage.py': 'original', 'main.py': 'same'},
                'candidate_hashes': {name: hashlib.sha256(text.encode()).hexdigest()
                                     for name, text in {'storage.py': 'changed', 'main.py': 'same'}.items()},
                'functional_passed': True, 'generation_authorized': True}

    def test_saved_evidence_does_not_satisfy_requirements(self):
        report = self.report(); before = copy.deepcopy(report)
        with patch('builtins.open', side_effect=AssertionError('No source access')):
            result = review_plan(document(), report)
        row = result['requirements'][0]
        self.assertTrue(row['file_evidence']['storage.py']['changed'])
        self.assertEqual(row['status'], 'not_verified')
        self.assertFalse(result['generation_authorized'])
        self.assertEqual(report, before)

    def test_mismatched_plan_and_unscoped_snapshots_rejected(self):
        for change in ('request', 'unscoped'):
            report = self.report()
            if change == 'request': report['request']['description'] = 'different task'
            else: report['final_files']['extra.py'] = 'unexpected'
            with self.subTest(change=change), self.assertRaises(SafetyError):
                review_plan(document(), report)

    def test_missing_and_mismatched_evidence_never_counts_as_change(self):
        for field in ('candidate_hashes', 'final_files', 'inspected_files'):
            report = self.report(); report[field].pop('storage.py')
            with self.subTest(field=field):
                row = review_plan(document(), report)['requirements'][0]
                self.assertIsNone(row['file_evidence']['storage.py']['changed'])
                self.assertEqual(row['status'], 'not_verified')

    def test_owner_mapping_is_offline_and_not_authority(self):
        value = document(); before = copy.deepcopy(value)
        with patch('builtins.open', side_effect=AssertionError('No source access')):
            plan = prepare_plan(value)
        self.assertEqual(value, before)
        self.assertEqual(plan['requirements'][0]['status'], 'not_verified')
        self.assertEqual(plan['source_state'], 'not_inspected')
        self.assertEqual(plan['operation_budget'], 6)
        for key in ('generation_authorized', 'execution_authorized', 'source_application_authorized'):
            self.assertIs(plan[key], False)
        plan['request']['description'] = 'changed'
        self.assertEqual(value, before)

    def test_two_file_requirements_and_readonly_context(self):
        value = document()
        value['request']['authorized_files']['test_storage.py'] = ['read', 'modify']
        value['requirements'].append({'id': 'tests', 'description': 'Cover missing and repeated IDs',
                                     'files': ['test_storage.py', 'main.py'], 'verification': ['manual_review']})
        self.assertEqual(len(prepare_plan(value)['requirements']), 2)

    def test_reject_incomplete_or_unauthorized_mappings(self):
        mutations = [lambda d: d['requirements'][0].update(files=['../storage.py']),
                     lambda d: d['requirements'][0].update(files=['main.py']),
                     lambda d: d['requirements'][0].update(files=['storage.py', 'storage.py']),
                     lambda d: d['requirements'][0].update(verification=['execute']),
                     lambda d: d['requirements'][0].update(verification=[]),
                     lambda d: d['requirements'][0].update(status='passed'),
                     lambda d: d.update(generation_authorized=True),
                     lambda d: d.update(requirements=[]),
                     lambda d: d['requirements'].append(copy.deepcopy(d['requirements'][0])),
                     lambda d: d['request']['authorized_files'].update({'new.py': ['create']}),
                     lambda d: d['request']['validation_requirements'].update(docker_execution=True)]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                value = document(); mutation(value)
                with self.assertRaises(SafetyError): prepare_plan(value)

    def test_cli_rejects_duplicate_json_and_large_inputs(self):
        for raw in (b'{"request":{},"request":{},"requirements":[]}', b'x' * 65537):
            with self.subTest(size=len(raw)), patch('pathlib.Path.open', mock_open(read_data=raw)), patch('sys.stdout', new_callable=io.StringIO):
                self.assertEqual(main(['owner.json']), 2)

    @patch('coding_plan.workload_guard', return_value=nullcontext())
    def test_cli_lists_exact_eligible_ranges_in_real_git_fixture(self, guard):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            source = base / 'source'
            source.mkdir()
            (source / 'storage.py').write_bytes(
                b'# Module\n'
                b'def first():\n'
                b'    def nested():\n'
                b'        return 1\n'
                b'    return nested()\n'
                b'\n'
                b'@decorator\n'
                b'def decorated():\n'
                b'    pass\n'
                b'\n'
                b'async def second():\n'
                b'    return 2\n'
                b'\n'
                b'class Example:\n'
                b'    def method(self):\n'
                b'        pass\n'
            )
            (source / 'main.py').write_bytes(b'def read_only():\n    pass\n')
            _git(source, 'init', '--quiet', '--initial-branch=main', '--template=')
            _git(source, 'add', '--', 'storage.py', 'main.py')
            _git(source, 'commit', '--quiet', '-m', 'Create trusted fixture')
            before = _source_snapshot(source)
            owner = document()
            owner['request']['source_repository'] = str(source)
            owner_file = base / 'owner.json'
            owner_file.write_text(json.dumps(owner), encoding='utf-8')
            with (
                patch('coding_plan.check_readiness', return_value={'ready': True}),
                patch('sys.stdout', new_callable=io.StringIO) as stdout,
            ):
                self.assertEqual(main([str(owner_file), '--function-ranges']), 0)
            result = json.loads(stdout.getvalue())
            self.assertEqual(result['starting_commit'], before['head'])
            self.assertEqual(result['function_ranges'], {'storage.py': [
                {'function': 'first', 'selection': {'filename': 'storage.py', 'start_line': 2, 'end_line': 5}},
                {'function': 'second', 'selection': {'filename': 'storage.py', 'start_line': 11, 'end_line': 12}},
            ]})
            self.assertFalse(result['generation_authorized'])
            self.assertFalse(result['execution_authorized'])
            self.assertFalse(result['source_application_authorized'])
            with (
                patch('coding_plan.check_readiness', return_value={'ready': True}),
                patch('sys.stdout', new_callable=io.StringIO) as stdout,
            ):
                self.assertEqual(main([str(owner_file), '--select-function', 'storage.py', 'second']), 0)
            task = json.loads(stdout.getvalue())
            self.assertEqual(task, {
                'request': owner['request'],
                'selections': [{'filename': 'storage.py', 'start_line': 11, 'end_line': 12}],
                'source_binding': {'starting_commit': before['head'], 'file_hashes': {
                    name: hashlib.sha256((source / name).read_bytes()).hexdigest()
                    for name in owner['request']['authorized_files']
                }},
            })
            self.assertEqual(_source_snapshot(source), before)
            self.assertEqual(guard.call_count, 2)

    @patch('coding_plan.workload_guard', return_value=nullcontext())
    def test_range_inspection_rejects_unready_before_source_access(self, _guard):
        with (
            patch('coding_plan.check_readiness', return_value={'ready': False}),
            patch('coding_plan._observe', side_effect=AssertionError('Unexpected source access')),
        ):
            with self.assertRaisesRegex(SafetyError, 'requires resource readiness'):
                inspect_function_ranges(document())

    @patch('coding_plan.workload_guard', return_value=nullcontext())
    def test_range_inspection_reports_syntax_error_for_selected_file(self, _guard):
        with (
            patch('coding_plan.check_readiness', return_value={'ready': True}),
            patch('coding_plan._observe', return_value=(None, {}, {'storage.py': 'def broken(\n'})) as observe,
        ):
            with self.assertRaisesRegex(SafetyError, 'Cannot inspect storage.py at line 1'):
                inspect_function_ranges(document())
        observe.assert_called_once_with('E:/explicit/project', ['storage.py'])

    def test_named_selection_rejects_scope_budget_and_missing_required_file_before_inspection(self):
        with patch('coding_plan._observe', side_effect=AssertionError('Unexpected source access')):
            for selection in ([('main.py', 'run')], [('../storage.py', 'run')],
                              [('storage.py', 'first'), ('storage.py', 'second')],
                              [('storage.py', 'first')] * 7, [('storage.py', 'name()')]):
                with self.subTest(selection=selection), self.assertRaises(SafetyError):
                    prepare_function_task(document(), selection)
            owner = document()
            owner['request']['authorized_files']['main.py'].append('modify')
            owner['requirements'][0]['files'].append('main.py')
            with self.assertRaisesRegex(SafetyError, 'every required changed file'):
                prepare_function_task(owner, [('storage.py', 'first')])

    @patch('coding_plan.workload_guard', return_value=nullcontext())
    def test_named_selection_rejects_duplicate_decorated_and_missing_definitions(self, _guard):
        for text in ('def run():\n    pass\ndef run():\n    pass\n',
                     '@decorator\ndef run():\n    pass\n', 'def different():\n    pass\n'):
            with (
                self.subTest(text=text),
                patch('coding_plan.check_readiness', return_value={'ready': True}),
                patch('coding_plan._observe', return_value=(None, {'head': 'abc'},
                                                            {'storage.py': text, 'main.py': ''})),
                self.assertRaisesRegex(SafetyError, 'one undecorated module-level definition named run'),
            ):
                prepare_function_task(document(), [('storage.py', 'run')])
