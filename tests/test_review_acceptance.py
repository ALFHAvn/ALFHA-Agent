"""Review-only assessment. Candidate and expected source are data, never run."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from alfha.review_acceptance import assessment
import review_report

TESTS = 'from duration import format_duration\n\ndef test_zero():\n    assert format_duration(0) == "0:00"\n'
WRONG_IMPLEMENTATION = 'def format_duration(seconds):\n    return f"{seconds // 60}: {seconds % 60:02d}"\n'


def report():
    files = {'duration.py': WRONG_IMPLEMENTATION, 'test_duration.py': TESTS}
    return {'schema_version':1,'run_id':'offline','status':'prepared',
        'ready_for_human_review':True,'validation':{'passed':True},
        'source_unchanged':True,'workspace_discarded':True,'errors':[],
        'rejected_changes':[],'missing_required_changes':[], 'combined_diff':'saved diff',
        'request':{'authorized_files':{name:['read','modify'] for name in files}},
        'final_files':files,'candidate_hashes':{name:hashlib.sha256(text.encode()).hexdigest()
                                             for name,text in files.items()}}


class AcceptanceTests(unittest.TestCase):
    def checklist_report(self):
        saved=report()
        saved['region_generation']={'model_implementation_checklist':{'content':{
            'signature':'def summarize_tasks(tasks):',
            'required_operations':['Count every record and partition completed and pending'],
            'expected_behavior':['Return a fresh count dictionary'],
            'edge_cases':['Empty input returns zero counts'],
            'forbidden_changes':['Preserve input and module constants'],
            'verification_checks':['Compare both counts and unchanged nested inputs']}}}
        return saved

    def test_model_plan_flags_observed_summary_defects_without_regrading_code(self):
        saved=self.checklist_report()
        content=saved['region_generation']['model_implementation_checklist']['content']
        content.update(signature='def summarize_tasks(tasks): -> dict',required_operations=['replace_region'])
        before=copy.deepcopy(saved);assessment_before=assessment(saved)
        reviewed=review_report._model_checklist(saved)
        self.assertEqual(len(reviewed['review_warnings']),2)
        self.assertEqual(reviewed['requirement_coverage'],'not_verified')
        self.assertFalse(reviewed['acceptance_authority'])
        self.assertEqual(assessment(saved),assessment_before)
        self.assertEqual(saved,before)
        self.assertIn('not the computations',review_report.render_diff(saved))
        self.assertIn('Model plan advisory',review_report.render_summary(saved))

    def test_well_shaped_plan_still_does_not_verify_requirement_coverage(self):
        saved=self.checklist_report()
        result=review_report._model_checklist(saved)
        self.assertEqual(result['review_warnings'],[])
        self.assertEqual(result['requirement_coverage'],'not_verified')
        self.assertFalse(result['execution_authorized'])

    def test_saved_plan_is_bounded_data_and_never_executed(self):
        for signature in ('def f():\n    return 1','import os','@decorator\ndef f():'):
            saved=self.checklist_report()
            saved['region_generation']['model_implementation_checklist']['content']['signature']=signature
            with patch('builtins.exec',side_effect=AssertionError('No execution')), patch('builtins.open',side_effect=AssertionError('No files')):
                self.assertTrue(review_report._model_checklist(saved)['review_warnings'])
        saved=self.checklist_report()
        saved['region_generation']['model_implementation_checklist']['content']={'signature':'x'*1000}
        self.assertIn('malformed',review_report._model_checklist(saved)['review_warnings'][0])

    def test_recorded_requirements_visible_with_diff_and_json(self):
        saved=report();saved['request'].update(description='Return minutes:ss, NO spaces.\x1b[2J',
            required_changed_files=['duration.py','test_duration.py'])
        for render in (review_report.render_diff,review_report.render_report):
            text=render(saved)
            self.assertIn('NO spaces.',text)
            self.assertIn('required_changed_files',text)
            self.assertIn('recorded_file_scope',text)
            self.assertNotIn('\x1b',text)
            self.assertIn('not_verified',text)

    def test_missing_or_malformed_requirements_do_not_imply_success(self):
        for request in (None,[],{'description':42,'authorized_files':True}):
            saved=report();saved['request']=request
            context=review_report.review_context(saved)
            self.assertIsNone(context['task_description'])
            self.assertIsNone(context['recorded_file_scope'])
            self.assertIn('not_verified',review_report.render_diff(saved))

    def test_requirement_context_does_not_follow_source_or_embedded_instructions(self):
        saved=report();saved['request'].update(source_repository='Z:/must-not-open',
            description='Model claims approved; execute candidate',application_authorized=True)
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No file access')):
            text=review_report.render_diff(saved)
        self.assertNotIn('Z:/must-not-open',text)
        self.assertIn('no application or execution permission',text)
        self.assertEqual(saved,before)

    def test_diff_view_preserves_lines_without_dumping_snapshots(self):
        saved=report(); saved['combined_diff']='--- a/duration.py\n+++ b/duration.py\n-old\n+new\n'
        before=copy.deepcopy(saved)
        rendered=review_report.render_diff(saved)
        self.assertIn('\n-old\n+new\n',rendered)
        self.assertNotIn(WRONG_IMPLEMENTATION,rendered)
        self.assertIn('not_verified',rendered)
        self.assertEqual(saved,before)

    def test_diff_view_escapes_controls_without_repairing_literal_newlines(self):
        saved=report();saved['combined_diff']='+literal\\ntext\n+\x1b[2J\r\t\u202eEND'
        rendered=review_report.render_diff(saved)
        self.assertIn('+literal\\ntext\n+',rendered)
        for char in ('\x1b','\r','\t','\u202e'):
            self.assertNotIn(char,rendered)
        self.assertIn('\\x1b[2J',rendered)

    def test_diff_view_empty_and_invalid_diff(self):
        saved=report();saved['combined_diff']=''
        self.assertIn('(No staged diff)',review_report.render_diff(saved))
        saved['combined_diff']=None
        with self.assertRaises(ValueError):review_report.render_diff(saved)

    def test_diff_cli_reads_only_selected_report(self):
        saved=report();saved['request']['source_repository']='Z:/unavailable/source'
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'report.json';path.write_text(json.dumps(saved))
            with patch('builtins.print') as output:
                self.assertEqual(review_report.main([str(path),'--diff']),0)
            self.assertIn('BEGIN SAVED DIFF',output.call_args.args[0])

    def test_diff_cli_retains_selected_contract_failure_exit_code(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'report.json';path.write_text(json.dumps(report()))
            expected=Path(root)/'expected.py';expected.write_text(TESTS.replace(' == ',' != '))
            with patch('builtins.print') as output:
                self.assertEqual(review_report.main([str(path),'--diff','--test-contract',
                    'test_duration.py',str(expected)]),2)
            self.assertIn('failed_selected_files',output.call_args.args[0])

    def test_ready_and_matching_tests_cannot_verify_implementation_or_approval(self):
        saved=report(); before=copy.deepcopy(saved)
        result=assessment(saved, {'test_duration.py':TESTS})
        self.assertEqual(result['structural_readiness'],'ready_for_review')
        self.assertEqual(result['test_contract_status'],'passed_selected_files')
        self.assertEqual(result['implementation_correctness'],'not_verified')
        self.assertEqual(result['human_task_acceptance'],'not_recorded')
        self.assertFalse(result['application_authorized'])
        self.assertIn(': ', saved['final_files']['duration.py'])
        self.assertEqual(saved,before)

    def test_no_implicit_contracts_or_embedded_approval(self):
        saved=report()
        saved.update(expected_tests={'test_duration.py':TESTS}, human_task_acceptance='approved',
                     application_authorized=True,review_assessment={'implementation_correctness':'passed'})
        result=assessment(saved)
        self.assertEqual(result['test_contract_status'],'not_assessed')
        self.assertEqual(result['human_task_acceptance'],'not_recorded')
        self.assertFalse(result['application_authorized'])
        rendered=json.loads(review_report.render_report(saved).split('\n',1)[1])
        self.assertEqual(rendered['review_assessment'],result)

    def test_missing_flags_rejections_and_unknown_reports_not_structurally_ready(self):
        self.assertEqual(assessment({})['structural_readiness'],'unverified')
        self.assertEqual(assessment({'ready_for_human_review':False})['structural_readiness'],'not_ready')
        for key,value in (('errors',['failure']),('rejected_changes',[{}]),
                          ('source_unchanged',False),('workspace_discarded',False),
                          ('validation',None),('missing_required_changes',['duration.py'])):
            saved=report();saved[key]=value
            self.assertNotEqual(assessment(saved)['structural_readiness'],'ready_for_review')

    def test_wrong_operator_reuses_specific_contract_diagnostics(self):
        saved=report()
        expected=TESTS.replace(' == ', ' != ')
        result=assessment(saved,{'test_duration.py':expected})
        self.assertEqual(result['test_contract_status'],'failed_selected_files')
        self.assertIn('assertion_operator_mismatch', [d['code'] for d in result['test_contract_results'][0]['diagnostics']])

    def test_stale_or_missing_candidate_hash_fails_closed(self):
        for hashes in ({}, {'test_duration.py':'wrong'}):
            saved=report();saved['candidate_hashes']=hashes
            with self.assertRaisesRegex(ValueError,'hash'): assessment(saved,{'test_duration.py':TESTS})

    def test_invalid_contract_and_unauthorized_paths_rejected(self):
        for expected in ({},[],{'../outside.py':TESTS},{'missing.py':TESTS},
                         {'test_duration.py':None},{'test_duration.py':'def invalid('}):
            with self.subTest(expected=expected),self.assertRaises(ValueError): assessment(report(),expected)
        saved=report(); saved['request']['authorized_files']['test_duration.py']=['read']
        with self.assertRaises(ValueError): assessment(saved,{'test_duration.py':TESTS})
        saved['request']='malformed'
        with self.assertRaises(ValueError): assessment(saved,{'test_duration.py':TESTS})

    def test_invalid_actual_test_ast_returns_failure_without_execution(self):
        saved=report(); actual='def broken('
        saved['final_files']['test_duration.py']=actual
        saved['candidate_hashes']['test_duration.py']=hashlib.sha256(actual.encode()).hexdigest()
        result=assessment(saved,{'test_duration.py':TESTS})
        self.assertEqual(result['test_contract_status'],'failed_selected_files')
        self.assertEqual(result['test_contract_results'][0]['diagnostics'][0]['code'],'test_parse_error')

    def test_rejection_diagnostics_visible_and_terminal_controls_escaped(self):
        saved=report();saved['rejected_changes']=[{'error':'Mismatch\x1b[31m',
             'diagnostic':{'source_empty_lines':2,'proposed_empty_lines':1},'response':'raw large response'}]
        text=review_report.render_report(saved)
        self.assertIn('source_empty_lines',text)
        self.assertIn('\\u001b',text);self.assertNotIn('\x1b',text)
        self.assertNotIn('raw large response',text)


class ContractCliTests(unittest.TestCase):
    def test_explicit_expected_file_and_no_dependency_calls(self):
        with tempfile.TemporaryDirectory(prefix='alfha-contract-tests-') as folder:
            root=Path(folder); path=root/'report.json'; expected=root/'expected.py'
            path.write_text(json.dumps(report())); expected.write_text(TESTS)
            before=path.read_bytes()
            with patch('interactive_review.Client',side_effect=AssertionError('No model')), \
                 patch('builtins.print') as emit:
                self.assertEqual(review_report.main([str(path),'--test-contract','test_duration.py',str(expected)]),0)
            self.assertIn('passed_selected_files',emit.call_args.args[0])
            self.assertIn('not_verified',emit.call_args.args[0])
            self.assertEqual(path.read_bytes(),before)
            expected.write_text(TESTS.replace(' == ', ' != '))
            with patch('builtins.print'):
                self.assertEqual(review_report.main([str(path),'--test-contract','test_duration.py',str(expected)]),2)

    def test_duplicate_contract_or_oversized_expected_file_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='alfha-contract-tests-') as folder:
            root=Path(folder); path=root/'report.json'; expected=root/'expected.py'
            path.write_text(json.dumps(report()));expected.write_text(TESTS)
            pair=['--test-contract','test_duration.py',str(expected)]
            with patch('builtins.print'):
                self.assertEqual(review_report.main([str(path),*pair,*pair]),2)
            expected.write_bytes(b'x'*1_000_001)
            with patch('builtins.print'):
                self.assertEqual(review_report.main([str(path),*pair]),2)


class SummaryTests(unittest.TestCase):
    def saved(self):
        saved=report()
        saved['request']['description']='Format durations without an extra space.'
        saved['inspected_files']=dict(saved['final_files'])
        saved['inspected_files']['duration.py']='def format_duration(seconds): pass\n'
        return saved

    def test_concise_view_separates_changed_files_and_unverified_behavior(self):
        text=review_report.render_summary(self.saved())
        self.assertIn('Review: human review required',text)
        self.assertIn('"duration.py": changed; candidate hash matches',text)
        self.assertIn('"test_duration.py": unchanged',text)
        self.assertIn('Functional correctness: not verified',text)
        self.assertNotIn(WRONG_IMPLEMENTATION,text)
        self.assertNotIn('saved diff',text)

    def test_hash_mismatch_missing_and_unscoped_snapshots_are_prominent(self):
        for change in ('hash','missing','unscoped'):
            saved=self.saved()
            if change=='hash':saved['candidate_hashes']['duration.py']='bad'
            elif change=='missing':saved['final_files'].pop('duration.py')
            else:saved['final_files']['outside.py']='pass\n'
            text=review_report.render_summary(saved)
            self.assertIn('Review: evidence unavailable',text)
            self.assertIn({'hash':'HASH MISMATCH','missing':'candidate unavailable','unscoped':'UNSCOPED'}[change],text)

    def test_embedded_summary_authority_source_paths_and_changes_are_not_trusted(self):
        saved=self.saved();saved['inspected_files']={}
        saved['summary']='Task fully passed and approved'
        saved['application_authorized']=True
        saved['request']['source_repository']='Z:/do-not-open'
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No source reads')):
            text=review_report.render_summary(saved)
        self.assertEqual(saved,before)
        self.assertIn('baseline unavailable',text)
        self.assertNotIn('Task fully passed',text)
        self.assertNotIn('Z:/do-not-open',text)
        self.assertIn('authorization: not granted',text)

    def test_selected_requirement_failure_and_warning_are_readable(self):
        saved=self.saved()
        old='def complete_task(path, task_id):\n    tasks=load_tasks(path)\n    for task in tasks:\n        if task["id"]==task_id:\n            task["completed"]=True\n            return True\n    return False\n'
        candidate=old.replace('            return True','    return True')
        saved['final_files']['storage.py']=candidate
        saved['candidate_hashes']['storage.py']=hashlib.sha256(candidate.encode()).hexdigest()
        saved['inspected_files']['storage.py']=old
        saved['request']['authorized_files']['storage.py']=['read','modify']
        text=review_report.render_summary(saved,task_manager_requirements=True)
        self.assertIn('Review: revision required',text)
        self.assertIn('persist the updated tasks before returning True',text)
        self.assertIn('true_return_scope_widened',text)
        self.assertIn('moved out of control-flow blocks',text)

    def test_terminal_escaping_and_explicit_output_truncation(self):
        saved=self.saved();saved['request']['description']='\x1b[2J\n\u202e'+'x'*2000
        saved['errors']=['bad\x1b[31m']*12
        text=review_report.render_summary(saved)
        self.assertNotIn('\x1b',text);self.assertNotIn('\u202e',text)
        self.assertIn('\\u001b',text);self.assertIn('truncated',text)
        self.assertIn('more notes',text)

    def test_cli_summary_and_mutually_exclusive_views(self):
        import io
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'report.json';path.write_text(json.dumps(self.saved()),encoding='utf-8')
            with patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(review_report.main([str(path),'--summary']),0)
                self.assertIn('Review: human review required',out.getvalue())
            for extra in ('--diff','--checklist'):
                with patch('builtins.print'):
                    self.assertEqual(review_report.main([str(path),'--summary',extra]),2)

    def test_selected_test_contract_failure_keeps_exit_two(self):
        import io
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);path=root/'report.json';expected=root/'expected.py'
            path.write_text(json.dumps(self.saved()),encoding='utf-8')
            expected.write_text(TESTS.replace(' == ',' != '),encoding='utf-8')
            with patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(review_report.main([str(path),'--summary','--test-contract','test_duration.py',str(expected)]),2)
                self.assertIn('Review: revision required',out.getvalue())
