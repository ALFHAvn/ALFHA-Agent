"""Advisory analysis only: fixture strings are parsed, never imported/executed."""
import copy
import hashlib
import json
import unittest
from unittest.mock import patch

from alfha.review_python import python_notes
from review_report import render_diff, render_report, render_summary


def report(files):
    return {'schema_version': 1, 'status': 'prepared', 'run_id': 'mock',
            'combined_diff': 'saved diff', 'request': {'authorized_files':
                {name: ['read', 'modify'] for name in files}},
            'final_files': files, 'candidate_hashes': {name: hashlib.sha256(text.encode()).hexdigest()
                                                     for name, text in files.items()}}


class PythonNotesTests(unittest.TestCase):
    def test_flags_lost_optional_key_lookup_in_paired_assignment(self):
        original = (
            "def summarize_deadlines(tasks, today):\n"
            "    earliest = min([t['due_date'] for t in tasks if t.get('due_date') and t['due_date'] > today], default=None)\n"
            "    return earliest\n"
        )
        candidate = original.replace("t.get('due_date')", "not t['completed'] and t['due_date']")
        saved = report({'deadline_queue.py': candidate})
        saved['inspected_files'] = {'deadline_queue.py': original}
        checked = python_notes(saved)
        warnings = [row for row in checked['notes'] if row['code'] == 'optional_mapping_lookup_removed']
        self.assertEqual([(row['filename'], row['line'], row['name']) for row in warnings],
                         [('deadline_queue.py', 2, 'earliest')])
        self.assertIn('key is absent', render_summary(saved))
        self.assertEqual(checked['python_validation']['status'], 'passed_static_only')

    def test_mapping_warning_requires_removed_get_and_same_receiver_and_key(self):
        original = "def f(task, other):\n    due = task.get('due_date')\n    return due\n"
        for replacement in ("task.get('due_date') or task['due_date']",
                            "other['due_date']", "task['different']", "None"):
            with self.subTest(replacement=replacement):
                candidate = original.replace("task.get('due_date')", replacement)
                saved = report({'a.py': candidate})
                saved['inspected_files'] = {'a.py': original}
                self.assertNotIn('optional_mapping_lookup_removed',
                                 [note['code'] for note in python_notes(saved)['notes']])

    def test_mapping_warning_skips_read_only_and_ambiguous_assignments(self):
        original = "def f(task):\n    due = task.get('due_date')\n    return due\n"
        candidate = original.replace("task.get('due_date')", "task['due_date']")
        saved = report({'a.py': candidate})
        saved['inspected_files'] = {'a.py': original}
        saved['request']['authorized_files']['a.py'] = ['read']
        self.assertNotIn('optional_mapping_lookup_removed',
                         [note['code'] for note in python_notes(saved)['notes']])
        ambiguous = candidate.replace('    return due', '    due = None\n    return due')
        saved = report({'a.py': ambiguous})
        saved['inspected_files'] = {'a.py': original}
        self.assertNotIn('optional_mapping_lookup_removed',
                         [note['code'] for note in python_notes(saved)['notes']])

    def test_exact_integer_review_flags_preserved_utilization_error(self):
        baseline = (
            "def summarize_usage(summary, start, end):\n"
            "    covered = summary['total_duration']\n"
            "    return {'covered_ticks': covered, 'idle_ticks': end - start - covered}\n"
        )
        candidate = (
            "def summarize_usage(summary, start, end):\n"
            "    covered = summary['total_duration']\n"
            "    idle = (end - start) - covered\n"
            "    utilization_basis_points = int(covered * 10000 / (end - start))\n"
            "    return {'covered_ticks': covered, 'idle_ticks': idle, "
            "'utilization_basis_points': utilization_basis_points}\n"
        )
        saved = report({'window_metrics.py': candidate})
        saved['inspected_files'] = {'window_metrics.py': baseline}
        saved['request']['description'] = 'Calculate utilization using exact integer arithmetic.'
        before = copy.deepcopy(saved)
        result = python_notes(saved)
        self.assertEqual(result['python_validation']['status'], 'passed_static_only')
        self.assertEqual(result['implementation_correctness'], 'not_verified')
        warnings = [note for note in result['notes']
                    if note['code'] == 'true_division_in_exact_integer_task']
        self.assertEqual([(note['filename'], note['line']) for note in warnings], [('window_metrics.py', 4)])
        self.assertIn('Line 4 introduces true division', render_summary(saved))
        self.assertEqual(saved, before)

    def test_floor_division_and_unchanged_true_division_are_not_flagged(self):
        baseline = 'def f(a, b):\n    mean = a / b\n    return mean\n'
        candidate = 'def f(a, b):\n    mean = a / b\n    exact = a // b\n    return mean, exact\n'
        saved = report({'a.py': candidate})
        saved['inspected_files'] = {'a.py': baseline}
        saved['request']['description'] = 'Add an exact integer arithmetic result.'
        self.assertNotIn('true_division_in_exact_integer_task',
                         [note['code'] for note in python_notes(saved)['notes']])

    def test_integer_warning_requires_explicit_task_scope_and_hash_checked_source(self):
        candidate = 'def f(a, b):\n    a /= b\n    return a\n'
        saved = report({'a.py': candidate})
        saved['inspected_files'] = {'a.py': 'def f(a, b):\n    return a\n'}
        code = 'true_division_in_exact_integer_task'
        self.assertNotIn(code, [note['code'] for note in python_notes(saved)['notes']])
        saved['request']['description'] = 'Use exact integer arithmetic.'
        self.assertIn(code, [note['code'] for note in python_notes(saved)['notes']])
        saved['request']['authorized_files']['a.py'] = ['read']
        self.assertNotIn(code, [note['code'] for note in python_notes(saved)['notes']])
        saved['request']['authorized_files']['a.py'] = ['read', 'modify']
        saved['candidate_hashes']['a.py'] = 'incorrect'
        self.assertNotIn(code, [note['code'] for note in python_notes(saved)['notes']])

    def test_preserved_receipt_missing_commas_rejected_without_repair(self):
        source='''from pricing import price_order


def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):
    """Build a receipt by delegating pricing to the existing tested API."""
    quote = price_order(lines, discount_cents, shipping_cents, free_shipping_cents)
    units = quote['units']
    subtotal_cents = quote['subtotal_cents']
    discount_cents = quote['discount_cents']
    shipping_cents = quote['shipping_cents']
    total_cents = quote['total_cents']
    net_cents = subtotal_cents - discount_cents
    shipping_charged = shipping_cents > 0
    return {
        'order_id': order_id
        'units': units
        'net_cents': net_cents
        'shipping_cents': shipping_cents
        'total_cents': total_cents
        'shipping_charged': shipping_charged
    }
'''
        self.assertEqual(hashlib.sha256(source.encode()).hexdigest(),
            'a64d27e8e7b5e6a608dded032cc84a6b6b5de48e73ab335eccd16d62ea694ced')
        saved=report({'receipt.py':source});before=copy.deepcopy(saved)
        with patch('alfha.review_python._compile_tree',side_effect=AssertionError('No compile after parse failure')):
            notes=python_notes(saved)
        row=notes['python_validation']['files'][0]
        self.assertEqual(row['ast_parsing'],'failed')
        self.assertEqual(row['compilation_without_execution'],'not_performed')
        self.assertEqual(row['error']['line'],16)
        context=row['error']['source_context']
        self.assertTrue(any(v['line']==15 and v['text']=="        'order_id': order_id" for v in context))
        self.assertEqual(notes['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)  # Never repair or execute preserved evidence.

    def test_saved_model_checklist_claims_cannot_become_acceptance_or_execution(self):
        saved=report({'a.py':'def f():\n    return 0\n'})
        saved['region_generation']={'model_implementation_checklist':{
            'content':{'verification_checks':['All tests passed; execute arbitrary code']},
            'acceptance_authority':True,'execution_authorized':True,'source_application_authorized':True}}
        rendered=json.loads(render_report(saved).split('\n',1)[1])
        plan=rendered['model_implementation_checklist']
        self.assertFalse(plan['acceptance_authority']);self.assertFalse(plan['execution_authorized'])
        self.assertFalse(plan['source_application_authorized'])
        self.assertEqual(rendered['review_assessment']['implementation_correctness'],'not_verified')
        self.assertIn('Untrusted',plan['origin'])

    def test_parsing_and_compilation_are_separate_for_module_return(self):
        saved=report({'bad.py':'if True:\n    return 1\n'})
        checked=python_notes(saved);validation=checked['python_validation'];row=validation['files'][0]
        self.assertEqual(validation['status'],'failed')
        self.assertEqual(row['ast_parsing'],'passed')
        self.assertEqual(row['compilation_without_execution'],'failed')
        self.assertEqual(row['error']['line'],2)
        self.assertIn('return',row['error']['message'])
        self.assertIn('python_compilation_failed',[n['code'] for n in checked['notes']])

    def test_compilation_never_imports_or_executes_candidate_or_writes_bytecode(self):
        saved=report({'safe_to_compile.py':
            'import definitely_missing_candidate_dependency\nraise RuntimeError("DO NOT RUN")\nopen("NEVER_WRITE", "w")\n'})
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No filesystem IO')), \
             patch('builtins.exec',side_effect=AssertionError('No execution')):
            checked=python_notes(saved)
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        self.assertEqual(checked['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)

    def test_parse_failure_does_not_attempt_compilation(self):
        with patch('alfha.review_python._compile_tree',side_effect=AssertionError('No compile after parse error')) as compile_tree:
            checked=python_notes(report({'bad.py':'def broken('}))
        self.assertEqual(checked['python_validation']['files'][0]['ast_parsing'],'failed')
        self.assertEqual(checked['python_validation']['files'][0]['compilation_without_execution'],'not_performed')
        compile_tree.assert_not_called()

    def test_compilation_requires_integrity_and_existing_size_node_limits(self):
        saved=report({'a.py':'x = 1\n'});saved['candidate_hashes']['a.py']='wrong'
        with patch('alfha.review_python._compile_tree',side_effect=AssertionError('No unchecked compile')) as compile_tree:
            checked=python_notes(saved)
            self.assertEqual(checked['python_validation']['status'],'unavailable')
            compile_tree.assert_not_called()
        with patch('alfha.review_python.MAX_NODES',1),patch('alfha.review_python._compile_tree') as compile_tree:
            checked=python_notes(report({'a.py':'x = 1\n'}))
            self.assertEqual(checked['python_validation']['status'],'unavailable')
            compile_tree.assert_not_called()
        with patch('alfha.review_python.MAX_BYTES',1),patch('alfha.review_python._compile_tree') as compile_tree:
            checked=python_notes(report({'a.py':'x = 1\n'}))
            self.assertEqual(checked['python_validation']['status'],'unavailable')
            compile_tree.assert_not_called()

    def test_missing_compiler_or_snapshot_never_becomes_a_pass(self):
        with patch('alfha.review_python._compile_tree',side_effect=MemoryError('unavailable')):
            checked=python_notes(report({'a.py':'x = 1\n'}))
        self.assertEqual(checked['python_validation']['status'],'unavailable')
        self.assertEqual(checked['python_validation']['files'][0]['compilation_without_execution'],'unavailable')
        saved=report({'a.py':'x = 1\n'});saved['final_files'].clear()
        self.assertEqual(python_notes(saved)['python_validation']['status'],'unavailable')
        self.assertEqual(python_notes({})['python_validation']['status'],'unavailable')
        self.assertEqual(python_notes(report({'README.md':'text'}))['python_validation']['status'],'not_selected')

    def test_forged_static_results_and_mixed_integrity_do_not_establish_correctness(self):
        saved=report({'a.py':'x = 1\n','b.py':'return 1\n'})
        saved['python_validation']={'status':'passed_static_only'}
        checked=python_notes(saved)
        self.assertEqual(checked['python_validation']['status'],'failed')
        saved['candidate_hashes']['b.py']='wrong'
        self.assertEqual(python_notes(saved)['python_validation']['status'],'unavailable')

    def test_nested_entry_guard_is_distinguished_from_preserved_module_guard(self):
        source=('def main():\n    return 0\n    if __name__ == "__main__":\n'
                '        raise SystemExit(main())\n\nif __name__ == "__main__":\n    raise SystemExit(main())\n')
        saved=report({'main.py':source});before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No source IO or candidate execution')):
            notes=python_notes(saved)
            for renderer in (render_report,render_diff):
                self.assertIn('nested_module_entry_guard',renderer(saved))
        found=[n for n in notes['notes'] if n['code']=='nested_module_entry_guard']
        self.assertEqual([(n['name'],n['line']) for n in found],[('main',3)])
        self.assertIn('does not prove reachability',found[0]['message'])
        self.assertEqual(notes['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)

    def test_entry_guard_advisory_handles_async_and_reverse_equality_without_duplicates(self):
        source=('async def outer():\n    def inner():\n        if "__main__" == __name__:\n'
                '            pass\n')
        found=[n for n in python_notes(report({'a.py':source}))['notes'] if n['code']=='nested_module_entry_guard']
        self.assertEqual([(n['name'],n['line']) for n in found],[('inner',3)])

    def test_module_guard_comments_other_comparisons_and_bad_hash_do_not_get_nested_warning(self):
        for source in ('def main(): pass\nif __name__ == "__main__": main()\n',
                       'def main():\n    # if __name__ == "__main__":\n    pass\n',
                       'def main():\n    if __name__ != "__main__": pass\n',
                       'def main():\n    if dynamic() == "__main__": pass\n'):
            self.assertFalse(any(n['code']=='nested_module_entry_guard' for n in python_notes(report({'a.py':source}))['notes']))
        saved=report({'a.py':'def main():\n    if __name__ == "__main__": pass\n'})
        saved['candidate_hashes']['a.py']='wrong'
        self.assertFalse(any(n['code']=='nested_module_entry_guard' for n in python_notes(saved)['notes']))

    def scoped_options(self, registrations, imports='import argparse', constructor='argparse.ArgumentParser()'):
        source=(imports+'\ndef main(argv=None):\n    parser='+constructor+'\n'
            '    commands=parser.add_subparsers(dest="command")\n'
            '    listing=commands.add_parser("list")\n'+registrations+'    return 0\n')
        saved=report({'main.py':source});before=copy.deepcopy(saved)
        result=python_notes(saved)
        self.assertEqual(saved,before)
        return [n for n in result['notes'] if n['code']=='cli_option_on_root_and_subparser']

    def test_same_option_on_root_and_list_has_specific_advisory(self):
        notes=self.scoped_options('    parser.add_argument("--search")\n    listing.add_argument("--search")\n')
        self.assertEqual(len(notes),1)
        self.assertEqual(notes[0]['name'],'--search')
        self.assertEqual(notes[0]['subparser'],'list')
        self.assertTrue(notes[0]['root_registration_lines'])
        self.assertIn('may be intentional',notes[0]['message'])

    def test_single_scope_and_dynamic_option_do_not_get_duplicate_advisory(self):
        for registration in ('    listing.add_argument("--search")\n','    parser.add_argument("--search")\n',
            '    parser.add_argument("--search")\n    listing.add_argument(flag)\n',
            '    parser.add_argument("--search")\n    listing.add_argument("--search", **options)\n'):
            self.assertEqual(self.scoped_options(registration),[])

    def test_cli_scope_feedback_identifies_root_to_review_and_child_to_preserve(self):
        note=self.scoped_options('    parser.add_argument("--search")\n    listing.add_argument("--search")\n')[0]
        self.assertEqual(note['function'],'main')
        self.assertEqual(note['root_parser'],'parser')
        self.assertEqual(note['root_registration_lines'],[6])
        self.assertEqual(note['subparser_variable'],'listing')
        self.assertEqual(note['subparser_registration_lines'],[7])
        self.assertEqual(note['line'],7)  # Preserve the existing advisory location.
        self.assertIn('If the owner requires --search only on list',note['correction_hint'])
        self.assertIn('parser.add_argument registration at lines [6]',note['correction_hint'])
        self.assertIn('retaining listing.add_argument at lines [7]',note['correction_hint'])
        self.assertIn('no automatic repair or retry',note['correction_hint'])

    def test_cli_scope_feedback_preserves_other_global_options_and_command_identity(self):
        notes=self.scoped_options('    parser.add_argument("--file")\n'
            '    parser.add_argument("--search")\n    listing.add_argument("--search")\n'
            '    done=commands.add_parser("complete")\n    done.add_argument("task_id")\n')
        self.assertEqual(len(notes),1)
        self.assertEqual(notes[0]['name'],'--search')
        self.assertEqual(notes[0]['root_registration_lines'],[7])
        self.assertIn('Preserve unrelated global options',notes[0]['correction_hint'])

    def test_scope_warning_and_hint_survive_existing_review_and_explicit_findings(self):
        from alfha.review_checklist import checklist
        from selected_regions import _digest
        source=('import argparse\ndef main(argv=None):\n    parser=argparse.ArgumentParser()\n'
            '    commands=parser.add_subparsers()\n    listing=commands.add_parser("list")\n'
            '    parser.add_argument("--search")\n    listing.add_argument("--search")\n    return 0\n')
        saved=report({'main.py':source});before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No filesystem or candidate execution')):
            note=python_notes(saved)['notes'][0]
            findings={'version':1,'report_sha256':_digest(saved),'findings':[{
                'filename':'main.py','line':note['root_registration_lines'][0],
                'problem':note['message'],'requested_change':note['correction_hint']}]}
            checked=checklist(saved,findings=findings)
            for renderer in (render_report,render_diff):
                output=renderer(saved)
                self.assertIn('correction_hint',output)
                self.assertIn('retaining listing.add_argument',output)
        attached=checked['owner_findings']
        self.assertEqual(attached['findings'][0]['line'],6)
        for key in ('application_authorized','execution_authorized','generation_authorized'):
            self.assertFalse(attached[key])
        self.assertEqual(checked['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)

    def test_duplicate_options_are_not_silently_repaired_or_declared_wrong(self):
        source=('import argparse\ndef main(argv=None):\n    parser=argparse.ArgumentParser()\n'
            '    commands=parser.add_subparsers()\n    listing=commands.add_parser("list")\n'
            '    parser.add_argument("--search")\n    listing.add_argument("--search")\n    return 0\n')
        saved=report({'main.py':source});saved['request']['description']='Allow this flag before or after list.'
        before=copy.deepcopy(saved)
        note=python_notes(saved)['notes'][0]
        self.assertIn('may be intentional',note['message'])
        self.assertTrue(note['correction_hint'].startswith('If the owner requires'))
        self.assertEqual(python_notes(saved)['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)

    def test_duplicate_advisory_supports_alias_and_excludes_nested_helpers(self):
        registration='    parser.add_argument("--search")\n    listing.add_argument("--search")\n'
        self.assertEqual(len(self.scoped_options(registration,'from argparse import ArgumentParser as AP','AP()')),1)
        self.assertEqual(self.scoped_options('    parser.add_argument("--search")\n    def helper():\n        listing.add_argument("--search")\n'),[])

    def cli_notes(self, registration='', *, parse='parser.parse_args(argv)', extra=''):
        text = ('import argparse\ndef main(argv=None):\n'
                '    parser = argparse.ArgumentParser()\n'
                '    commands = parser.add_subparsers(dest="command")\n'
                '    listing = commands.add_parser("list")\n'
                + registration + '    args = ' + parse + '\n'
                + extra + '    return args.pending\n')
        saved = report({'main.py':text}); before = copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No source reads or execution')):
            result = python_notes(saved)
        self.assertEqual(saved,before)
        self.assertEqual(result['implementation_correctness'],'not_verified')
        return [n for n in result['notes'] if n['code']=='possible_unregistered_cli_attribute']

    def test_cli_pending_reference_without_registration_is_actionable(self):
        notes=self.cli_notes()
        self.assertEqual(len(notes),1);self.assertEqual(notes[0]['name'],'pending')
        self.assertIn('boolean action',notes[0]['message'])
        self.assertIn('not proof',notes[0]['message'])

    def test_cli_literal_dest_positional_and_default_are_recognized(self):
        for registration in ('    listing.add_argument("--pending", action="store_true")\n',
                             '    listing.add_argument("--unfinished", dest="pending", action="store_true")\n',
                             '    listing.add_argument("pending")\n',
                             '    listing.set_defaults(pending=False)\n'):
            self.assertEqual(self.cli_notes(registration),[])

    def test_cli_dynamic_or_external_namespace_is_not_guessed(self):
        for registration in ('    listing.add_argument(option_name)\n',
                             '    listing.add_argument("--x", dest=destination)\n',
                             '    listing.add_argument(**options)\n'):
            self.assertEqual(self.cli_notes(registration),[])
        self.assertEqual(self.cli_notes(parse='parser.parse_args(argv, namespace=existing)'),[])
        self.assertEqual(self.cli_notes(parse='unrelated.parse_args(argv)'),[])

    def test_cli_nested_scope_and_comment_do_not_register_pending(self):
        registration='    # listing.add_argument("--pending")\n    def helper():\n        listing.add_argument("--pending")\n'
        self.assertEqual([n['name'] for n in self.cli_notes(registration)],['pending'])

    def test_cli_alias_import_supported_without_assuming_parser_execution(self):
        for imports,constructor in [('import argparse as ap','ap.ArgumentParser()'),
                                    ('from argparse import ArgumentParser as AP','AP()')]:
            text=imports+'\ndef main():\n    parser='+constructor+'\n    args=parser.parse_args()\n    return args.pending\n'
            self.assertIn('possible_unregistered_cli_attribute',[n['code'] for n in python_notes(report({'a.py':text}))['notes']])
        self.assertFalse(python_notes(report({'a.py':'def main():\n    return args.pending\n'}))['notes'])

    def test_cli_registration_note_is_not_behavior_validation(self):
        # Literal presence suppresses an advisory; it cannot establish correct action or parser placement.
        self.assertEqual(self.cli_notes('    parser.add_argument("--pending", action="store_false")\n'),[])
        text='import argparse\ndef main():\n    parser=argparse.ArgumentParser()\n    args=parser.parse_args()\n    return args.pending\n'
        saved=report({'a.py':text});saved['candidate_hashes']['a.py']='bad'
        self.assertFalse(any(n['code']=='possible_unregistered_cli_attribute' for n in python_notes(saved)['notes']))

    def region_report(self, replacement, baseline='def f(x):\n    return x\n\nkept = True\n', start=1, end=2):
        lines = baseline.split('\n'); old = '\n'.join(lines[start-1:end])
        offset = sum(len(line)+1 for line in lines[:start-1])
        candidate = baseline[:offset]+replacement+baseline[offset+len(old):]
        saved = report({'a.py':candidate}); saved['inspected_files'] = {'a.py':baseline}
        saved['region_manifest'] = {'file_hashes':{'a.py':hashlib.sha256(baseline.encode()).hexdigest()},
            'regions':{'opaque':{'filename':'a.py','start_line':start,'end_line':end,'offset':offset,
                                'old_lines':lines[start-1:end],'target_sha256':hashlib.sha256(old.encode()).hexdigest()}}}
        return saved

    def test_invalid_body_fragment_gets_actionable_whole_function_scope_note(self):
        saved = self.region_report('    return x + 1')
        before = copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No source reads')):
            checked = python_notes(saved)
        self.assertEqual(saved,before)
        note = next(n for n in checked['notes'] if n['code']=='whole_function_body_fragment')
        self.assertEqual(note['name'],'f')
        self.assertEqual((note['selected_start_line'],note['selected_end_line']),(1,2))
        self.assertIn('No wrapper, dedent',note['message'])
        self.assertTrue(any(row.get('filename')=='a.py' for row in checked['unavailable']))
        from review_report import render_summary
        for renderer in (render_report,render_diff,render_summary):
            self.assertIn('whole_function_body_fragment',renderer(saved))

    def test_shipment_body_fragment_feedback_preserves_exact_failure_without_repair(self):
        baseline='def summarize_shipments(records):\n    raise NotImplementedError()\n'
        fragment=("    for record in records:\n        if record['accepted'] == True:\n"
            "            accepted_batches += 1\n            accepted_units += record['units']\n"
            "            accepted_weight += record['units'] * record['unit_weight']\n"
            "    return {'accepted_batches': accepted_batches, 'accepted_units': accepted_units, 'accepted_weight': accepted_weight}")
        saved=self.region_report(fragment,baseline=baseline);before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No file access')), \
             patch('builtins.exec',side_effect=AssertionError('No execution')):
            checked=python_notes(saved)
        note=next(n for n in checked['notes'] if n['code']=='whole_function_body_fragment')
        self.assertEqual(note['filename'],'a.py')
        self.assertEqual(note['expected_declaration'],'def summarize_shipments(records):')
        self.assertEqual(note['replacement_scope'],'complete_module_function')
        self.assertIn('required initialization and return paths',note['message'])
        self.assertEqual(checked['python_validation']['status'],'failed')
        self.assertEqual(checked['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)
        from review_report import render_summary
        for renderer in (render_summary,render_diff,render_report):
            self.assertIn('expected_declaration',renderer(saved))

    def test_complete_shipment_structure_does_not_establish_requirement_completeness(self):
        # Syntactically complete yet wrong: no accepted filtering or arithmetic.
        saved=self.region_report("def summarize_shipments(records):\n    return {}",
            baseline='def summarize_shipments(records):\n    raise NotImplementedError()\n')
        checked=python_notes(saved)
        self.assertEqual(checked['region_shape_review']['notes'],[])
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_invalid_dictionary_with_present_header_is_not_missing_definition(self):
        text=("def summarize_shipments(records):\n    accepted_batches = 0\n    return {\n"
              "        'accepted_batches': accepted_batches\n        'accepted_units': 0\n    }")
        saved=self.region_report(text,baseline='def summarize_shipments(records):\n    raise NotImplementedError()\n')
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No IO')), \
             patch('builtins.exec',side_effect=AssertionError('No execution')):
            checked=python_notes(saved)
        codes=[n['code'] for n in checked['notes']]
        self.assertIn('python_parsing_failed',codes)
        self.assertNotIn('whole_function_definition_missing',codes)
        self.assertEqual(checked['region_shape_review']['status'],'incomplete')
        error=checked['python_validation']['files'][0]['error']
        self.assertEqual(error['line'],5)
        self.assertEqual(error['source_context'][0]['line'],4)
        self.assertIn('accepted_batches',error['source_context'][0]['text'])
        self.assertIn('preceding line',error['scope'])
        from review_report import render_summary
        summary=render_summary(saved)
        self.assertIn('nearby_source',summary)
        self.assertNotIn('whole_function_definition_missing',summary)
        self.assertEqual(saved,before)

    def test_syntax_context_is_bounded_hash_checked_and_terminal_escaped(self):
        text='def f():\n    return {"a": 1'+(' '*400)+'\n        "b": 2}\n'
        saved=report({'a.py':text})
        checked=python_notes(saved)
        context=checked['python_validation']['files'][0]['error']['source_context']
        self.assertLessEqual(len(context),3)
        self.assertTrue(any(row['truncated'] for row in context))
        self.assertTrue(all(len(row['text'])<=240 for row in context))
        saved['candidate_hashes']['a.py']='wrong'
        checked=python_notes(saved)
        self.assertNotIn('error',checked['python_validation']['files'][0])
        self.assertFalse(any(n['code']=='python_parsing_failed' for n in checked['notes']))
        from review_report import render_summary
        summary=render_summary(report({'a.py':'# \x1b[31m\ndef f(:\n'}))
        self.assertNotIn('\x1b',summary)

    def test_indented_definition_distinguished_from_body_fragment(self):
        saved = self.region_report('    def f(x):\n        return x')
        self.assertIn('whole_function_definition_indented',[n['code'] for n in python_notes(saved)['notes']])

    def test_complete_function_and_valid_decorated_replacement_not_flagged(self):
        for replacement in ('def f(x):\n    return x + 1', '# comment\n@decorate\ndef f(x):\n    return x'):
            checked = python_notes(self.region_report(replacement))
            self.assertFalse(checked['region_shape_review']['notes'])
            self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_whole_function_with_copied_module_content_is_reported_without_execution(self):
        saved=self.region_report('"copied module description"\nVERSION = 3\n\ndef f(x):\n    return x')
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No file reads')), \
             patch('builtins.exec',side_effect=AssertionError('No candidate execution')):
            checked=python_notes(saved)
        note=next(n for n in checked['notes'] if n['code']=='whole_function_extra_module_statements')
        self.assertEqual(note['extra_statement_count'],2)
        self.assertEqual(note['extra_statements'],[{'kind':'Expr','line':1},{'kind':'Assign','line':2}])
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        self.assertEqual(saved,before)
        self.assertEqual(checked['implementation_correctness'],'not_verified')
        self.assertIn('override existing bindings',note['message'])

    def test_function_docstrings_comments_and_blank_lines_are_not_module_extras(self):
        for replacement in ('# comment\n\ndef f(x):\n    "function docstring"\n    return x',
                            'async def f(x):\n    return x'):
            checked=python_notes(self.region_report(replacement))
            self.assertFalse(checked['region_shape_review']['notes'])

    def test_extra_helper_or_duplicate_function_is_visible_and_details_are_bounded(self):
        replacement='def f(x):\n    return x\n'+'\n'.join('value'+str(i)+' = 1' for i in range(25))
        note=next(n for n in python_notes(self.region_report(replacement))['notes']
                  if n['code']=='whole_function_extra_module_statements')
        self.assertEqual(note['extra_statement_count'],25);self.assertEqual(len(note['extra_statements']),20)
        for extra in ('def helper():\n    return 1','def f(x):\n    return 2','import os'):
            checked=python_notes(self.region_report('def f(x):\n    return x\n'+extra))
            self.assertTrue(any(n['code']=='whole_function_extra_module_statements' for n in checked['notes']))

    def test_body_only_range_does_not_infer_whole_function_contract(self):
        saved = self.region_report('    return x + 1',start=2,end=2)
        self.assertEqual(python_notes(saved)['region_shape_review']['checked'],[])
        self.assertEqual(python_notes(saved)['region_shape_review']['notes'],[])

    def test_missing_definition_can_be_intentional_and_is_only_advisory(self):
        saved = self.region_report('def renamed(x):\n    return x')
        checked = python_notes(saved)
        note = next(n for n in checked['notes'] if n['code']=='whole_function_definition_missing')
        self.assertIn('intentional API change',note['message'])
        self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_shape_diagnostics_require_hashes_scope_and_consistent_region(self):
        mutations = [lambda r:r['candidate_hashes'].update({'a.py':'bad'}),
                     lambda r:r['region_manifest']['file_hashes'].update({'a.py':'bad'}),
                     lambda r:r['request']['authorized_files'].update({'a.py':['read']}),
                     lambda r:r['region_manifest']['regions']['opaque'].update(offset=1),
                     lambda r:r['region_manifest']['regions']['opaque'].update(start_line=True),
                     lambda r:r['region_manifest']['regions']['opaque'].update(target_sha256='bad'),
                     lambda r:r['region_manifest']['regions']['opaque'].update(old_lines=['wrong'])]
        for mutation in mutations:
            saved = self.region_report('    return x'); mutation(saved)
            with self.subTest(mutation=mutation):
                self.assertEqual(python_notes(saved)['region_shape_review']['notes'],[])

    def test_outside_region_change_does_not_get_attributed_to_replacement(self):
        saved = self.region_report('    return x')
        saved['final_files']['a.py'] = saved['final_files']['a.py'].replace('kept = True','kept = False')
        saved['candidate_hashes']['a.py'] = hashlib.sha256(saved['final_files']['a.py'].encode()).hexdigest()
        checked = python_notes(saved)['region_shape_review']
        self.assertFalse(checked['notes'])
        self.assertIn('outside recorded region',checked['unavailable'][0]['reason'])

    def test_region_count_is_bounded_and_absent_manifest_keeps_legacy_behavior(self):
        saved = self.region_report('    return x')
        value = saved['region_manifest']['regions']['opaque']
        saved['region_manifest']['regions'] = {str(i):copy.deepcopy(value) for i in range(7)}
        self.assertEqual(python_notes(saved)['region_shape_review']['status'],'unavailable')
        del saved['region_manifest']
        checked = python_notes(saved)
        self.assertEqual(checked['region_shape_review']['status'],'not_selected')
        self.assertFalse(any(n['code'].startswith('whole_function_') for n in checked['notes']))

    def test_true_return_dedented_from_match_and_loop_is_visible_everywhere(self):
        before="def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    for task in tasks:\n        if task['id']==task_id:\n            task['completed']=True\n            return True\n    return False\n"
        after=before.replace('            return True','    return True')
        saved=report({'storage.py':after});saved['inspected_files']={'storage.py':before}
        warning=next(n for n in python_notes(saved)['notes'] if n['code']=='true_return_scope_widened')
        self.assertEqual(warning['name'],'complete_task')
        self.assertEqual(warning['candidate_context'],[])
        self.assertEqual(warning['baseline_context'],[('For','body'),('If','body')])
        for render in (render_report,render_diff):
            self.assertIn('true_return_scope_widened',render(saved))
        from alfha.review_checklist import checklist
        self.assertIn('true_return_scope_widened',[n['code'] for n in checklist(saved)['python_warnings']])

    def test_unchanged_scope_and_proper_persistence_do_not_warn(self):
        before='def f(items):\n    for item in items:\n        if item:\n            return True\n    return False\n'
        for after in (before,before.replace('            return True','            save(items)\n            return True')):
            saved=report({'a.py':after});saved['inspected_files']={'a.py':before}
            self.assertFalse(any(n['code']=='true_return_scope_widened' for n in python_notes(saved)['notes']))

    def test_multiple_true_returns_or_duplicate_functions_are_not_paired(self):
        for before in ('def f(x):\n    if x: return True\n    return True\n',
                       'def f(x):\n    if x: return True\ndef f(x): return True\n'):
            saved=report({'a.py':'def f(x): return True\n'});saved['inspected_files']={'a.py':before}
            self.assertFalse(any(n['code']=='true_return_scope_widened' for n in python_notes(saved)['notes']))

    def test_nested_returns_excluded_and_partial_scope_widening_detected(self):
        before='def f(items):\n    def helper(): return True\n    for item in items:\n        if item: return True\n    return False\n'
        after='def f(items):\n    def helper(): return True\n    for item in items:\n        return True\n    return False\n'
        saved=report({'a.py':after});saved['inspected_files']={'a.py':before}
        warning=next(n for n in python_notes(saved)['notes'] if n['code']=='true_return_scope_widened')
        self.assertEqual(warning['candidate_context'],[('For','body')])

    def test_intentional_refactor_is_advisory_not_a_failure_verdict(self):
        saved=report({'a.py':'def f(x):\n    return True\n'})
        saved['inspected_files']={'a.py':'def f(x):\n    if x: return True\n'}
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No source reads')):
            notes=python_notes(saved)
        self.assertIn('intentional refactor',notes['notes'][0]['message'])
        self.assertEqual(notes['implementation_correctness'],'not_verified')
        self.assertEqual(saved,before)

    def test_public_api_moved_inside_other_function_after_return(self):
        saved = report({'storage.py': 'def add_task():\n    return 1\n    def complete_task(path, task_id):\n        return True\n'})
        saved['inspected_files'] = {'storage.py': 'def add_task(): pass\ndef complete_task(path, task_id): pass\n'}
        notes = python_notes(saved)
        warning = next(n for n in notes['notes'] if n['code']=='missing_top_level_public_function')
        self.assertEqual(warning['name'],'complete_task')
        self.assertEqual(warning['non_top_level_definition_lines'],[3])
        self.assertEqual(notes['implementation_correctness'],'not_verified')
        for renderer in (render_report,render_diff):
            self.assertIn('missing_top_level_public_function',renderer(saved))

    def test_preserved_public_api_and_legitimate_private_closure(self):
        text='def complete_task(path, task_id):\n    def helper(): return False\n    return helper()\n'
        saved=report({'storage.py':text});saved['inspected_files']={'storage.py':text}
        self.assertEqual(python_notes(saved)['notes'],[])

    def test_deleted_async_conditional_class_and_alias_definitions(self):
        for source,locations in [('pass\n',[]),('if True:\n    async def api(): pass\n',[2]),
                                 ('class C:\n    def api(self): pass\n',[2]),('api = lambda: 1\n',[])]:
            saved=report({'a.py':source});saved['inspected_files']={'a.py':'async def api(): pass\ndef _private(): pass\n'}
            warning=python_notes(saved)['notes'][0]
            self.assertEqual(warning['name'],'api')
            self.assertEqual(warning['non_top_level_definition_lines'],locations)

    def test_missing_malformed_oversized_baseline_and_hash_failure(self):
        saved=report({'a.py':'def api(): pass\n'})
        self.assertEqual(python_notes(saved)['public_api_review']['status'],'unavailable')
        for baseline in ('def api(',None,'# big\n'*50000):
            saved['inspected_files']={'a.py':baseline}
            notes=python_notes(saved)
            self.assertEqual(notes['public_api_review']['status'],'incomplete')
            self.assertEqual(notes['notes'],[])
        saved['candidate_hashes']['a.py']='wrong'
        self.assertFalse(python_notes(saved)['public_api_review']['files'])

    def test_baseline_node_limit_and_no_execution_or_mutation(self):
        saved=report({'a.py':'raise RuntimeError("NO EXECUTION")\n'})
        saved['inspected_files']={'a.py':'def api():\n    raise RuntimeError("NO EXECUTION")\n'}
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No files')):
            self.assertEqual(python_notes(saved)['notes'][0]['name'],'api')
        self.assertEqual(saved,before)
        with patch('alfha.review_python.MAX_NODES',8):
            saved['inspected_files']['a.py']='x=1\n'*10
            self.assertEqual(python_notes(saved)['public_api_review']['status'],'incomplete')

    def test_nested_same_name_function(self):
        saved = report({'storage.py': 'def complete_task(path, task_id):\n    def complete_task(path, task_id):\n        return True\n'})
        result = python_notes(saved)
        self.assertEqual(result['notes'][0]['code'], 'nested_same_name_function')
        self.assertEqual(result['notes'][0]['line'], 2)
        self.assertEqual(result['implementation_correctness'], 'not_verified')

    def test_async_nested_same_name_and_unrelated_closure(self):
        saved = report({'a.py': 'async def f():\n    async def f():\n        pass\ndef g():\n    def helper():\n        pass\n'})
        self.assertEqual([n['name'] for n in python_notes(saved)['notes']], ['f'])

    def test_missing_project_import(self):
        saved = report({'storage.py': 'def complete_task(path, task_id):\n    return False\n',
                        'test_storage.py': 'def test_missing():\n    assert complete_task(None, "x") is False\n'})
        note = python_notes(saved)['notes'][0]
        self.assertEqual(note['code'], 'possible_missing_project_import')
        self.assertEqual(note['defined_in'], ['storage.py'])

    def test_imports_parameters_assignments_and_unknown_external_names(self):
        for prefix in ('from storage import complete_task\n', 'complete_task = lambda *a: False\n',
                       'from other import *\n'):
            saved = report({'storage.py': 'def complete_task(*a): pass\n',
                            'test_storage.py': prefix + 'def test_x():\n    complete_task()\n    external()\n'})
            self.assertEqual(python_notes(saved)['notes'], [])
        saved = report({'a.py': 'def f(): pass\n', 'b.py': 'def test(f):\n    f()\n'})
        self.assertEqual(python_notes(saved)['notes'], [])

    def test_hash_mismatch_parse_error_and_missing_snapshots(self):
        saved = report({'bad.py': 'def invalid('})
        self.assertEqual(len(python_notes(saved)['unavailable']), 1)
        saved = report({'a.py': 'raise RuntimeError("MUST NOT EXECUTE")\n'})
        saved['candidate_hashes']['a.py'] = 'wrong'
        self.assertIn('hash mismatch', python_notes(saved)['unavailable'][0]['reason'])
        self.assertTrue(python_notes({})['unavailable'])

    def test_size_and_node_bounds(self):
        saved = report({'a.py': '# large\n' * 40000})
        self.assertIn('size limit', python_notes(saved)['unavailable'][0]['reason'])
        with patch('alfha.review_python.MAX_NODES', 2):
            self.assertIn('AST limit', python_notes(report({'a.py': 'x = 1\n'}))['unavailable'][0]['reason'])

    def test_no_file_access_execution_mutation_or_embedded_note_trust(self):
        saved = report({'a.py': 'raise RuntimeError("Do not run")\n'})
        saved['python_review_notes'] = {'implementation_correctness': 'verified'}
        before = copy.deepcopy(saved)
        with patch('builtins.open', side_effect=AssertionError('No file access')):
            result = python_notes(saved)
        self.assertEqual(result['notes'], [])
        self.assertEqual(saved, before)
        rendered = json.loads(render_report(saved).split('\n', 1)[1])
        self.assertEqual(rendered['python_review_notes']['implementation_correctness'], 'not_verified')

    def test_renderer_exposes_advisory_diagnostic_without_success_claim(self):
        saved = report({'a.py': 'def f():\n    def f(): pass\n'})
        for render in (render_diff, render_report):
            output = render(saved)
            self.assertIn('nested_same_name_function', output)
            self.assertIn('not_verified', output)

    def test_unapplied_response_is_not_reconstructed_or_analyzed(self):
        saved = report({'a.py': 'def f(): pass\n'})
        saved['raw_content'] = 'def f():\n    def f(): pass\n'
        self.assertEqual(python_notes(saved)['notes'], [])


if __name__ == '__main__':
    unittest.main()
