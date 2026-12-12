"""Saved checklist fixtures are parsed, never executed."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from alfha.review_checklist import checklist
from review_report import main
from alfha.review_findings import bind_findings
from selected_regions import _digest
from tests.test_review_acceptance import report

BASE='import unittest\n\nclass Tests(unittest.TestCase):\n    def test_old(self):\n        self.assertTrue(True)\n'


def sample(candidate=BASE):
    saved=report()
    saved['request']['description']='Persist the result; preserve unrelated data.'
    saved['request']['authorized_files']['test_api.py']=['read','modify']
    saved['final_files']['test_api.py']=candidate
    saved['candidate_hashes']['test_api.py']=hashlib.sha256(candidate.encode()).hexdigest()
    return saved


class ChecklistTests(unittest.TestCase):
    def search_sample(self, root=True):
        from tests.test_review_python import report as python_report
        source=('import argparse\ndef main(argv=None):\n    parser=argparse.ArgumentParser()\n'
                '    commands=parser.add_subparsers(dest="command")\n    listing=commands.add_parser("list")\n'
                +('    parser.add_argument("--search", help="Cosmetic change")\n' if root else '')+
                '    listing.add_argument("--search")\n    return 0\n')
        return python_report({'main.py':source})

    def test_explicit_search_scope_rejects_compilable_cosmetic_change_without_inference(self):
        from review_report import render_summary
        saved=self.search_sample();before=copy.deepcopy(saved)
        self.assertEqual(checklist(saved)['requirements_review']['status'],'human_review_required')
        saved['requirements_review']={'status':'passed'}  # Embedded claims have no authority.
        checked=checklist(saved,list_only_search=True)
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        self.assertEqual(checked['requirements_review']['status'],'needs_revision')
        self.assertEqual(checked['requirements_review']['selected_check_result']['status'],'conflict_observed')
        self.assertTrue(render_summary(saved,list_only_search=True).startswith('Review: revision required'))
        self.assertFalse(checked['application_authorized'])
        self.assertEqual(checked['functional_execution'],'not_performed')
        del saved['requirements_review'];self.assertEqual(saved,before)

    def test_absence_of_scope_conflict_never_establishes_task_success(self):
        from tests.test_review_python import report as python_report
        for saved in (self.search_sample(root=False),python_report({'main.py':'def main():\n    return 0\n'})):
            # Correct-looking registration and missing registration alike are not proof.
            checked=checklist(saved,list_only_search=True)
            self.assertEqual(checked['requirements_review']['status'],'human_review_required')
            self.assertEqual(checked['requirements_review']['selected_check_result']['status'],'no_literal_duplicate_conflict_observed')
            self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_search_scope_missing_evidence_and_invalid_selections_fail_closed(self):
        for value in (None,1,'true'):
            with self.assertRaises(ValueError):checklist(self.search_sample(),list_only_search=value)
        with self.assertRaises(ValueError):checklist(self.search_sample(),list_only_search=True,task_manager_requirements=True)
        for mutate in (lambda s:s['candidate_hashes'].update({'main.py':'0'*64}),
                       lambda s:s['final_files'].pop('main.py')):
            saved=self.search_sample();mutate(saved)
            self.assertEqual(checklist(saved,list_only_search=True)['requirements_review']['status'],'unavailable')

    def test_search_scope_cli_returns_revision_exit_and_never_executes(self):
        saved=self.search_sample()
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'report.json';path.write_text(json.dumps(saved))
            with patch('builtins.exec',side_effect=AssertionError('No candidate execution')), \
                 patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(main([str(path),'--summary','--task-manager-search-scope']),2)
            self.assertIn('Review: revision required',out.getvalue())
            self.assertEqual(json.loads(path.read_bytes()),saved)
            with patch('sys.stdout',new_callable=io.StringIO):
                self.assertEqual(main([str(path),'--diff','--task-manager-search-scope']),2)

    def test_compiler_failure_is_revision_required_despite_recorded_ast_ready(self):
        from review_report import render_summary,render_diff
        saved=sample();saved['final_files']['duration.py']='if True:\n    return 1\n'
        saved['candidate_hashes']['duration.py']=hashlib.sha256(saved['final_files']['duration.py'].encode()).hexdigest()
        checked=checklist(saved)
        self.assertEqual(checked['structural_readiness'],'ready_for_review')
        self.assertEqual(checked['python_validation']['status'],'failed')
        self.assertTrue(render_summary(saved).startswith('Review: revision required'))
        self.assertIn('python_compilation_failed',render_diff(saved))
        self.assertEqual(checked['functional_execution'],'not_performed')
        self.assertFalse(checked['application_authorized'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'report.json';path.write_text(json.dumps(saved))
            with patch('sys.stdout',new=io.StringIO()) as out:
                self.assertEqual(main([str(path),'--summary']),2)
            self.assertIn('Python parsing/compilation: failed',out.getvalue())

    def test_unavailable_compilation_is_reported_without_trusting_embedded_claims(self):
        from review_report import render_summary
        saved=sample();saved['python_validation']={'status':'passed_static_only'}
        with patch('alfha.review_python._compile_tree',side_effect=RuntimeError('compiler blocked')):
            checked=checklist(saved)
            self.assertEqual(checked['python_validation']['status'],'unavailable')
            self.assertTrue(render_summary(saved).startswith('Review: evidence unavailable'))
        self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_structure_pass_does_not_verify_behavior_or_acceptance(self):
        result=checklist(sample(),preservation={'test_api.py':{'baseline_source':BASE}})
        self.assertEqual(result['test_preservation_status'],'passed_structure_only')
        self.assertEqual(result['implementation_correctness'],'not_verified')
        self.assertEqual(result['requirements_review']['status'],'human_review_required')
        self.assertFalse(result['application_authorized'])

    def test_scaffold_loss_parse_failure_and_unavailable_baseline(self):
        for candidate in ('pass\n','    def bad(): pass\n'):
            result=checklist(sample(candidate),preservation={'test_api.py':{'baseline_source':BASE}})
            self.assertEqual(result['test_preservation_status'],'failed_or_unavailable')
        self.assertEqual(checklist(sample(),preservation={'test_api.py':{}})['test_preservation_status'],'failed_or_unavailable')

    def test_explicit_import_allowance_only(self):
        saved=sample('from storage import complete_task\n'+BASE)
        selected={'test_api.py':{'baseline_source':BASE}}
        self.assertEqual(checklist(saved,preservation=selected)['test_preservation_status'],'failed_or_unavailable')
        selected['test_api.py']['allowed_import_additions']=[['storage','complete_task']]
        self.assertEqual(checklist(saved,preservation=selected)['test_preservation_status'],'passed_structure_only')

    def test_hash_scope_path_and_selection_validation(self):
        for mutate in (lambda r:r['candidate_hashes'].update({'test_api.py':'bad'}),
                       lambda r:r['request']['authorized_files'].update({'test_api.py':['read']})):
            saved=sample();mutate(saved)
            with self.assertRaises(ValueError):checklist(saved,preservation={'test_api.py':{'baseline_source':BASE}})
        for selection in ({},[],{'../escape.py':{'baseline_source':BASE}}, {'test_api.py':{'unexpected':True}}):
            with self.assertRaises(ValueError):checklist(sample(),preservation=selection)

    def test_report_claims_do_not_select_baselines_or_restore_authority(self):
        saved=sample();saved['preservation']={'passed':True,'baseline_path':'Z:/never-open'}
        saved['application_authorized']=True
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No file access')):
            result=checklist(saved)
        self.assertEqual(result['test_preservation_status'],'not_selected')
        self.assertFalse(result['application_authorized'])
        self.assertEqual(saved,before)

    def test_api_warnings_and_parse_unavailable_remain_separate(self):
        saved=sample('    def bad(): pass\n')
        saved['inspected_files']={'duration.py':'def deleted(): pass\n'}
        result=checklist(saved)
        self.assertTrue(result['python_warnings'])
        self.assertTrue(result['python_unavailable'])

    def test_contract_failure_separate_from_preservation(self):
        from tests.test_review_acceptance import TESTS
        result=checklist(sample(),expected_tests={'test_duration.py':TESTS+'\nx=1\n'},
                         preservation={'test_api.py':{'baseline_source':BASE}})
        self.assertEqual(result['test_contract_status'],'failed_selected_files')
        self.assertEqual(result['test_preservation_status'],'passed_structure_only')

    def test_cli_explicit_baseline_and_escaped_description(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);saved=sample('from storage import complete_task\n'+BASE)
            saved['request']['description']='inspect\x1b[2J'
            path=root/'report.json';base=root/'base.py'
            path.write_text(json.dumps(saved));base.write_text(BASE)
            args=[str(path),'--checklist','--preserve-unittest','test_api.py',str(base)]
            with patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(main(args),2)
                self.assertNotIn('\x1b',out.getvalue())
            with patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(main(args+['--allow-test-import','test_api.py','storage','complete_task']),0)
                self.assertEqual(json.loads(out.getvalue())['test_preservation_status'],'passed_structure_only')

    def test_cli_conflicts_duplicates_and_unselected_import_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'saved.json';path.write_text(json.dumps(sample()))
            baseline=Path(directory)/'base.py';baseline.write_text(BASE)
            for args in (['--diff','--checklist'], ['--preserve-unittest','test_api.py',str(baseline)],
                         ['--checklist','--allow-test-import','test_api.py','storage','complete_task'],
                         ['--checklist','--preserve-unittest','test_api.py',str(baseline),'--preserve-unittest','test_api.py',str(baseline)]):
                with patch('builtins.print'):
                    self.assertEqual(main([str(path),*args]),2)


class FindingTests(unittest.TestCase):
    def test_summary_keeps_selected_requirement_findings_visible_amid_many_errors(self):
        from review_report import render_summary
        saved=sample();saved['errors']=['Earlier diagnostic '+str(i) for i in range(15)]
        doc=self.document(saved)
        doc['findings']=doc['findings']*6
        text=render_summary(saved,findings=doc)
        self.assertIn('Selected requirement findings: 6',text)
        self.assertIn('"test_api.py":1: "Missing updated-state assertion"',text)
        self.assertIn('Requested change: "Assert the expected persisted state',text)
        self.assertIn('1 more selected findings; inspect --checklist',text)
        self.assertLess(text.index('Missing updated-state assertion'),text.index('Review notes:'))
        self.assertIn('caller notes, not independently verified',text)
        self.assertIn('authorization: not granted',text)
        saved['owner_findings']=doc
        self.assertNotIn('Selected requirement findings:',render_summary(saved))

    def test_receipt_passthrough_compiles_but_model_claims_do_not_verify_requirements(self):
        from tests.test_review_python import report as python_report
        from review_report import render_summary
        source=('from pricing import price_order\n\n\nfrom pricing import price_order\n\n'
                'def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):\n'
                '    """Build a receipt by delegating pricing to the existing tested API."""\n'
                '    return price_order(lines, discount_cents, shipping_cents, free_shipping_cents)\n')
        self.assertEqual(hashlib.sha256(source.encode()).hexdigest(),
            '398cad497b79edbc9c4ccbbcff96c62a7df31b09cfd408bdea6a18225d6c0eec')
        saved=python_report({'receipt.py':source})
        saved['request']['description']='Return a new six-key receipt including unchanged order_id.'
        saved['region_generation']={'model_implementation_checklist':{'content':
            {'expected_behavior':['Return all six required receipt keys.']}}}
        saved['requirements_review']={'status':'passed'}  # Untrusted saved assertion.
        doc={'version':1,'report_sha256':_digest(saved),'findings':[
            {'filename':'receipt.py','line':8,
             'problem':'Returns the pricing result directly, omitting receipt-only fields.',
             'requested_change':'Construct the independently required receipt; preserve order_id.'}]}
        before=copy.deepcopy(saved)
        checked=checklist(saved,findings=doc)
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        self.assertEqual(checked['requirements_review']['status'],'human_review_required')
        self.assertEqual(checked['implementation_correctness'],'not_verified')
        self.assertEqual(checked['functional_execution'],'not_performed')
        self.assertFalse(checked['application_authorized'])
        self.assertEqual(checked['owner_findings']['findings'],doc['findings'])
        self.assertIn('omitting receipt-only fields',render_summary(saved,findings=doc))
        self.assertEqual(saved,before)
        changed=copy.deepcopy(saved)
        changed['final_files']['receipt.py']=source.replace('return price_order','return other')
        with self.assertRaises(ValueError):checklist(changed,findings=doc)

    def document(self,saved):
        return {'version':1,'report_sha256':_digest(saved),'findings':[
            {'filename':'test_api.py','line':1,'problem':'Missing updated-state assertion',
             'requested_change':'Assert the expected persisted state after reloading.'}]}

    def test_bound_notes_no_authority_io_or_mutation(self):
        saved=sample();doc=self.document(saved);before=copy.deepcopy((saved,doc))
        with patch('builtins.open',side_effect=AssertionError('No files')):
            attached=checklist(saved,findings=doc)['owner_findings']
        self.assertEqual(attached['status'],'bound_saved_notes')
        self.assertFalse(attached['application_authorized'])
        self.assertFalse(attached['generation_authorized'])
        self.assertFalse(attached['execution_authorized'])
        self.assertEqual((saved,doc),before)

    def test_changed_report_and_candidate_hash_fail(self):
        saved=sample();doc=self.document(saved);saved['combined_diff']='changed'
        with self.assertRaises(ValueError):bind_findings(saved,doc)
        saved=sample();saved['candidate_hashes']['test_api.py']='wrong'
        with self.assertRaises(ValueError):bind_findings(saved,self.document(saved))
        saved=sample();doc=self.document(saved);saved['invalid_number']=float('nan')
        with self.assertRaises(ValueError):bind_findings(saved,doc)

    def test_unauthorized_paths_readonly_and_extra_fields(self):
        saved=sample()
        for name in ('../escape.py','absent.py','/outside.py'):
            doc=self.document(saved);doc['findings'][0]['filename']=name
            with self.assertRaises(ValueError):bind_findings(saved,doc)
        saved['request']['authorized_files']['test_api.py']=['read']
        with self.assertRaises(ValueError):bind_findings(saved,self.document(saved))
        saved=sample();doc=self.document(saved);doc['execution_authorized']=True
        with self.assertRaises(ValueError):bind_findings(saved,doc)

    def test_schema_count_line_and_text_bounds(self):
        saved=sample()
        for version in (True,2):
            doc=self.document(saved);doc['version']=version
            with self.assertRaises(ValueError):bind_findings(saved,doc)
        for value in (0,True,999,'1'):
            doc=self.document(saved);doc['findings'][0]['line']=value
            with self.assertRaises(ValueError):bind_findings(saved,doc)
        for value in (' ','x'*2001):
            doc=self.document(saved);doc['findings'][0]['problem']=value
            with self.assertRaises(ValueError):bind_findings(saved,doc)
        for rows in ([],[self.document(saved)['findings'][0]]*21):
            doc=self.document(saved);doc['findings']=rows
            with self.assertRaises(ValueError):bind_findings(saved,doc)
        doc=self.document(saved);doc['findings'][0]['unexpected']=True
        with self.assertRaises(ValueError):bind_findings(saved,doc)

    def test_embedded_findings_are_never_selected(self):
        saved=sample();saved['owner_findings']=self.document(saved)
        self.assertEqual(checklist(saved)['owner_findings']['status'],'not_selected')

    def test_cli_explicit_notes_escaped_and_checklist_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);saved=sample();doc=self.document(saved)
            doc['findings'][0]['problem']='untrusted\x1b[2J'
            report=root/'saved.json';notes=root/'notes.json'
            report.write_text(json.dumps(saved));notes.write_text(json.dumps(doc))
            with patch('sys.stdout',new_callable=io.StringIO) as out:
                self.assertEqual(main([str(report),'--checklist','--findings',str(notes)]),0)
                self.assertNotIn('\x1b',out.getvalue())
                self.assertEqual(json.loads(out.getvalue())['owner_findings']['status'],'bound_saved_notes')
            with patch('builtins.print'):
                self.assertEqual(main([str(report),'--findings',str(notes)]),2)

    def test_cli_malformed_duplicate_and_oversized_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);report=root/'saved.json';report.write_text(json.dumps(sample()))
            notes=root/'notes.json'
            for text in ('{','{"version":1,"version":1}', ' '*65537):
                notes.write_text(text)
                with patch('builtins.print'):
                    self.assertEqual(main([str(report),'--checklist','--findings',str(notes)]),2)


class RequirementSelectionTests(unittest.TestCase):
    def saved(self, save=False):
        text='def complete_task(path, task_id):\n    tasks=load_tasks(path)\n'
        if save:text+='    save_tasks(path, tasks)\n'
        text+='    return True\n'
        saved=sample()
        saved['final_files']['storage.py']=text
        saved['candidate_hashes']['storage.py']=hashlib.sha256(text.encode()).hexdigest()
        saved['request']['authorized_files']['storage.py']=['read','modify']
        return saved

    def test_explicit_check_exposes_missing_save_despite_structural_readiness(self):
        saved=self.saved()
        result=checklist(saved,task_manager_requirements=True)
        self.assertEqual(result['requirements_review']['status'],'needs_revision')
        detail=result['requirements_review']['selected_check_result']
        plan=result['requirements_review']['revision_plan']
        self.assertEqual(plan['status'],'proposed_for_human_review')
        self.assertEqual(plan['candidate_sha256'],saved['candidate_hashes']['storage.py'])
        self.assertFalse(plan['source_application'])
        self.assertIn('persist the updated tasks',detail['diagnostics'][0])
        self.assertEqual(result['implementation_correctness'],'not_verified')
        self.assertFalse(result['application_authorized'])

    def test_positive_observations_never_grant_correctness_or_acceptance(self):
        result=checklist(self.saved(True),task_manager_requirements=True)
        self.assertEqual(result['requirements_review']['status'],'human_review_required')
        self.assertEqual(result['functional_execution'],'not_performed')
        self.assertEqual(result['human_task_acceptance'],'not_recorded')

    def test_report_cannot_select_or_spoof_requirement_results(self):
        saved=self.saved()
        saved['task_manager_requirements']=True
        saved['requirements_review']={'status':'passed'}
        saved['source_repository']='Z:/do-not-follow'
        before=copy.deepcopy(saved)
        with patch('builtins.open',side_effect=AssertionError('No files')):
            default=checklist(saved)
            selected=checklist(saved,task_manager_requirements=True)
        self.assertNotIn('selected_check',default['requirements_review'])
        self.assertEqual(selected['requirements_review']['status'],'needs_revision')
        self.assertEqual(saved,before)
        for invalid in ('true',1,None,{}):
            with self.assertRaises(ValueError):checklist(saved,task_manager_requirements=invalid)

    def test_unavailable_hash_or_scope_evidence_cannot_be_green(self):
        for corrupt in ('hash','scope'):
            saved=self.saved(True)
            if corrupt=='hash':saved['candidate_hashes']['storage.py']='wrong'
            else:saved['request']['authorized_files']['storage.py']=['read']
            self.assertEqual(checklist(saved,task_manager_requirements=True)['requirements_review']['status'],'unavailable')

    def test_cli_status_and_checklist_only_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'saved.json'
            for save,expected in ((False,2),(True,0)):
                path.write_text(json.dumps(self.saved(save)),encoding='utf-8')
                with patch('sys.stdout',new_callable=io.StringIO) as out:
                    self.assertEqual(main([str(path),'--checklist','--task-manager-requirements']),expected)
                    result=json.loads(out.getvalue())
                    self.assertEqual(result['implementation_correctness'],'not_verified')
                for extra in ([],['--diff']):
                    with patch('builtins.print'):
                        self.assertEqual(main([str(path),'--task-manager-requirements',*extra]),2)


if __name__=='__main__':unittest.main()
