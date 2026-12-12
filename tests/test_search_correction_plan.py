"""Feedback task data only; no generation, import or execution of candidate code."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).parent.parent
def read(path):return json.loads((ROOT/path).read_bytes())


class SearchCorrectionPlanTests(unittest.TestCase):
    def setUp(self):
        self.before=read('evaluations/task_manager_search_fresh_plan.json')
        self.after=read('evaluations/task_manager_search_correction_plan.json')

    def test_only_task_feedback_changes_the_model_template(self):
        expected=copy.deepcopy(self.before['template'])
        description=self.after['request']['description']
        self.assertTrue(description.startswith(self.before['request']['description']))
        expected['request']['description']=description
        context=json.loads(expected['normalized_payload']['messages'][1]['content'])
        context['task']=description
        expected['normalized_payload']['messages'][1]['content']=json.dumps(context,ensure_ascii=True,indent=2)
        self.assertEqual(self.after['template'],expected)
        self.assertIn('NO root/global --search registration',description)
        self.assertIn('baseline remains unchanged',description)

    def test_authority_scope_limits_source_and_acceptance_do_not_expand(self):
        for key in ('source_snapshot','acceptance_path','acceptance_sha256','baseline_provenance','model',
                    'generation_profile','presentation','operation_budget','maximum_requests','retries','authorization'):
            self.assertEqual(self.after[key],self.before[key])
        self.assertFalse(any(self.after['authorization'].values()))
        self.assertTrue(self.after['previous_invocation']['authorization_expired'])
        self.assertEqual(self.after['previous_invocation']['model_requests'],1)
        self.assertEqual(self.after['previous_invocation']['main_candidate_sha256'],
                         'c895e79f8eefef064ecb5b2ea2c184342b7faf5eab5dee429a092f8e505b71e3')

    def test_new_task_matches_frozen_feedback_and_selections(self):
        path=ROOT/self.after['task_path'];task=json.loads(path.read_bytes())
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),self.after['task_sha256'])
        self.assertEqual(task['request'],self.after['request'])
        self.assertEqual(task['selections'],read(self.before['task_path'])['selections'])
        self.assertEqual(task['request']['authorized_files'],{'main.py':['read','modify'],'storage.py':['read']})

    def test_failed_context_uses_exact_unrepaired_candidate_not_original_baseline(self):
        plan=read('evaluations/task_manager_search_failed_context_plan.json')
        self.assertEqual(plan['context_provenance']['kind'],'exact_failed_model_candidate_not_repaired')
        self.assertEqual(plan['context_provenance']['source_hashes'],{
            'main.py':'1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4',
            'storage.py':'0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02'})
        self.assertEqual(plan['template']['file_hashes'],plan['context_provenance']['source_hashes'])
        context=json.loads(plan['template']['normalized_payload']['messages'][1]['content'])
        region=context['selected_regions']['selected-region-1']
        self.assertEqual((region['start_line'],region['end_line']),(8,41))
        self.assertIn("    parser.add_argument('--search', type=str, default='')",region['selected_source_lines'])
        self.assertIn("    list_parser.add_argument('--search', type=str, default='')",region['selected_source_lines'])
        self.assertEqual(region['kind'],'whole_module_function')

    def test_failed_context_does_not_change_acceptance_settings_or_authority(self):
        plan=read('evaluations/task_manager_search_failed_context_plan.json')
        for key in ('model','presentation','generation_profile','operation_budget','maximum_requests',
                    'retries','authorization','acceptance_path','acceptance_sha256'):
            self.assertEqual(plan[key],self.after[key])
        self.assertFalse(any(plan['authorization'].values()))
        self.assertEqual(plan['request']['authorized_files'],self.after['request']['authorized_files'])
        self.assertNotEqual(plan['request']['source_repository'],self.after['request']['source_repository'])
        self.assertEqual(plan['template']['normalized_payload']['options'],self.after['template']['normalized_payload']['options'])
        self.assertEqual(plan['template']['http_timeout_seconds'],180)
        self.assertEqual(hashlib.sha256((ROOT/plan['acceptance_path']).read_bytes()).hexdigest(),plan['acceptance_sha256'])

    def test_failed_context_task_and_explicit_diagnostic_are_frozen_consistently(self):
        plan=read('evaluations/task_manager_search_failed_context_plan.json')
        task=read(plan['task_path'])
        self.assertEqual(hashlib.sha256((ROOT/plan['task_path']).read_bytes()).hexdigest(),plan['task_sha256'])
        self.assertEqual(task,{'request':plan['request'],'selections':plan['selections']})
        description=task['request']['description']
        self.assertTrue(description.startswith(read('pilots/task_manager/search_task.json')['request']['description']))
        self.assertIn('exact previous failed candidate',description)
        self.assertIn('no root/global registration',description)
        self.assertIn(plan['observed_diagnostic']['correction_hint'],description)
        self.assertEqual(plan['observed_diagnostic']['root_registration_lines'],[11])
        self.assertEqual(plan['observed_diagnostic']['subparser_registration_lines'],[15])

    def test_single_process_plan_changes_launch_only_not_model_request_or_authority(self):
        before=read('evaluations/task_manager_search_failed_context_plan.json')
        after=read('evaluations/task_manager_search_single_process_plan.json')
        for key in ('template','request','selections','task_sha256','source_snapshot',
                    'acceptance_path','acceptance_sha256','operation_budget','maximum_requests',
                    'retries','authorization','model','generation_profile','presentation'):
            self.assertEqual(after[key],before[key])
        self.assertEqual(after['previous_plan_sha256'],hashlib.sha256(
            (ROOT/'evaluations/task_manager_search_failed_context_plan.json').read_bytes()).hexdigest())
        # Consumed historical plan: retain its original command identity, never rebind it.
        self.assertEqual(after['command_source_sha256'],
                         '0306b4a050c20afa922d7a86f35ae72febd520de2f5aa13fe9bf7b165bf7e8ed')
        self.assertFalse(any(after['authorization'].values()))

    def test_consumed_plan_rejects_a_changed_command_without_rewriting_history(self):
        from coding_review import _read_plan
        from git_checkpoints import SafetyError
        path=ROOT/'evaluations/task_manager_search_single_process_plan.json'
        plan=read(path.relative_to(ROOT).as_posix())
        with self.assertRaises(SafetyError):
            _read_plan(path,hashlib.sha256(path.read_bytes()).hexdigest(),ROOT/plan['task_path'],
                       plan['request'],plan['selections'],plan['model'],plan['template']['expected_model_digest'])

    def test_qwen3_comparison_changes_only_model_identity_in_the_frozen_request(self):
        before=read('evaluations/task_manager_search_single_process_plan.json')
        after=read('evaluations/task_manager_search_qwen3_plan.json')
        expected=copy.deepcopy(before['template'])
        expected['normalized_payload']['model']='qwen3:4b'
        expected['expected_model_digest']='359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
        self.assertEqual(after['template'],expected)
        for key in ('request','selections','task_sha256','source_snapshot','acceptance_path',
                    'acceptance_sha256','operation_budget','maximum_requests','retries','authorization',
                    'generation_profile','presentation','protected_source_snapshots'):
            self.assertEqual(after[key],before[key])
        self.assertEqual(after['model'],'qwen3:4b')

    def test_qwen3_preparation_is_bound_to_current_command_without_reusing_approval(self):
        from coding_workflow import MODEL
        after=read('evaluations/task_manager_search_qwen3_plan.json')
        self.assertEqual(MODEL,'qwen3:4b')
        self.assertFalse(any(after['authorization'].values()))
        self.assertEqual(after['command_source_sha256'],
                         'a2ca0252da16773157a1faaf65ed1ea6de300fc97fc315cc18314c854544449a')
        self.assertEqual(after['previous_plan_sha256'],hashlib.sha256(
            (ROOT/'evaluations/task_manager_search_single_process_plan.json').read_bytes()).hexdigest())
        self.assertEqual(after['template']['http_timeout_seconds'],180)

    def test_statement_plan_narrows_selection_without_weakening_behavioral_acceptance(self):
        before=read('evaluations/task_manager_search_qwen3_plan.json')
        after=read('evaluations/task_manager_search_statement_plan.json')
        for key in ('source_snapshot','acceptance_path','acceptance_sha256','operation_budget',
                    'maximum_requests','retries','authorization','model','generation_profile','protected_source_snapshots'):
            self.assertEqual(after[key],before[key])
        self.assertEqual(after['request']['authorized_files'],before['request']['authorized_files'])
        self.assertEqual(after['selections'],[{'filename':'main.py','start_line':11,'end_line':11}])
        self.assertEqual(after['presentation'],'legacy')
        self.assertTrue(after['scope_provenance']['not_independent_implementation'])
        context=json.loads(after['template']['normalized_payload']['messages'][1]['content'])
        selected=next(iter(context['selected_regions'].values()))
        self.assertEqual(selected,after['selections'][0])
        line=context['initial_file_lines']['main.py'][10]
        self.assertEqual(line,"    parser.add_argument('--search', type=str, default='')")
        self.assertEqual(hashlib.sha256(line.encode()).hexdigest(),after['template']['regions'][0]['target_sha256'])
        self.assertEqual(after['template']['file_hashes'],before['template']['file_hashes'])

    def test_statement_task_is_explicitly_frozen_and_carries_no_authority(self):
        plan=read('evaluations/task_manager_search_statement_plan.json');task=read(plan['task_path'])
        self.assertEqual(task,{'request':plan['request'],'selections':plan['selections']})
        self.assertEqual(hashlib.sha256((ROOT/plan['task_path']).read_bytes()).hexdigest(),plan['task_sha256'])
        original=read('pilots/task_manager/search_task.json')['request']['description']
        requirements=original.split('Replace only the complete selected main function',1)[0]
        self.assertTrue(plan['request']['description'].startswith(requirements))
        self.assertIn('reviewer-localized',plan['request']['description'])
        self.assertFalse(any(plan['authorization'].values()))
        # Consumed historical command pin must not be rewritten after later adapter changes.
        self.assertEqual(plan['command_source_sha256'],'dd3506baa8b4617e8ffc8842df248efaaec88cada266ce308d95d2922cb9acfb')
        self.assertEqual(plan['template']['normalized_payload']['format']['properties']['changes']['maxItems'],6)

    def test_selected_statement_plan_freezes_exact_scope_without_renewing_authority(self):
        before=read('evaluations/task_manager_search_statement_plan.json')
        plan=read('evaluations/task_manager_search_selected_statement_plan.json')
        for key in ('request','selections','source_snapshot','protected_source_snapshots','task_path',
                    'task_sha256','acceptance_path','acceptance_sha256','pending_cases_sha256',
                    'model','presentation','generation_profile','operation_budget','maximum_requests','retries','authorization'):
            self.assertEqual(plan[key],before[key])
        self.assertTrue(plan['include_selected_source'])
        self.assertFalse(any(plan['authorization'].values()))
        self.assertEqual(plan['previous_plan_sha256'],hashlib.sha256(
            (ROOT/'evaluations/task_manager_search_statement_plan.json').read_bytes()).hexdigest())
        self.assertEqual(plan['command_source_sha256'],'e7eaf96a7c0ddbce2a5a98d1876815b93fe0563740de77c04897a00e8b48b5cb')
        context=json.loads(plan['template']['normalized_payload']['messages'][1]['content'])
        card=context['selected_regions']['selected-region-1']
        self.assertEqual(card['selected_source_lines'],[context['initial_file_lines']['main.py'][10]])
        self.assertEqual((card['start_line'],card['end_line']),(11,11))
        self.assertEqual(plan['template']['prompt_version'],'selected-regions-request-2-selected-source-v1')
        self.assertEqual(plan['template']['http_timeout_seconds'],180)
        self.assertEqual(plan['template']['normalized_payload']['options'],before['template']['normalized_payload']['options'])
        self.assertEqual(plan['template']['normalized_payload']['format'],before['template']['normalized_payload']['format'])
        self.assertEqual(set(plan['independent_static_acceptance']),{
            'proposal_applicability','python_parsing_and_compilation','statement_placement',
            'surrounding_source_bytes','complete_function_and_module','overall_static_completion','functional_correctness'})

    def test_selected_statement_static_oracle_distinguishes_local_correction_from_scope_loss(self):
        import ast
        plan=read('evaluations/task_manager_search_selected_statement_plan.json')
        context=json.loads(plan['template']['normalized_payload']['messages'][1]['content'])
        baseline='\n'.join(context['initial_file_lines']['main.py'])
        lines=baseline.split('\n');target=lines[10]
        prefix='\n'.join(lines[:10])+'\n';suffix='\n'+'\n'.join(lines[11:])
        self.assertEqual(prefix+target+suffix,baseline)
        # Trusted fixture transformation only, not a model result or an executed program.
        corrected=prefix+suffix
        tree=ast.parse(baseline)
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        removed=next(n for n in main.body if n.lineno==11)
        self.assertEqual(ast.unparse(removed.value.func),'parser.add_argument')
        main.body.remove(removed)
        self.assertEqual(ast.dump(tree,include_attributes=False),ast.dump(ast.parse(corrected),include_attributes=False))
        compile(ast.parse(corrected),'<trusted-static-oracle>','exec',dont_inherit=True)
        # An oversized source tail preserves byte prefix/suffix but fails stronger criteria.
        copied=prefix+'\n'.join(lines[10:])+suffix
        self.assertTrue(copied.startswith(prefix) and copied.endswith(suffix))
        self.assertNotEqual(ast.dump(tree,include_attributes=False),ast.dump(ast.parse(copied),include_attributes=False))
        with self.assertRaises(SyntaxError):compile(ast.parse(copied),'<trusted-scope-loss>','exec',dont_inherit=True)

    def test_feedback_plan_changes_only_task_text_in_the_exact_model_request(self):
        before=read('evaluations/task_manager_search_selected_statement_plan.json')
        plan=read('evaluations/task_manager_search_statement_feedback_plan.json')
        expected=copy.deepcopy(before['template'])
        request=copy.deepcopy(before['request']);request['description']+=plan['feedback_suffix']
        expected['request']=request
        context=json.loads(expected['normalized_payload']['messages'][1]['content'])
        context['task']=request['description']
        expected['normalized_payload']['messages'][1]['content']=json.dumps(context,ensure_ascii=True,indent=2)
        self.assertEqual(plan['request'],request)
        self.assertEqual(plan['template'],expected)
        for key in ('source_snapshot','protected_source_snapshots','selections','acceptance_path','acceptance_sha256',
                    'pending_cases_sha256','independent_static_acceptance','scope_provenance','model','presentation',
                    'generation_profile','include_selected_source','operation_budget','maximum_requests','retries','authorization'):
            self.assertEqual(plan[key],before[key])
        self.assertFalse(any(plan['authorization'].values()))
        self.assertEqual(plan['feedback_cycle'],{'maximum_fresh_requests':1,'automatic_retry':False,
            'unrestricted_loop':False,'failed_response_is_context_only':True,'functional_execution':'not_authorized'})
        task=ROOT/plan['task_path']
        self.assertEqual(hashlib.sha256(task.read_bytes()).hexdigest(),plan['task_sha256'])
        self.assertEqual(json.loads(task.read_bytes()),{'request':request,'selections':plan['selections']})
        self.assertEqual(plan['previous_plan_sha256'],hashlib.sha256(
            (ROOT/'evaluations/task_manager_search_selected_statement_plan.json').read_bytes()).hexdigest())

    def test_feedback_keeps_archived_response_and_exact_diagnostic_separate_from_live_ids(self):
        plan=read('evaluations/task_manager_search_statement_feedback_plan.json');feedback=plan['feedback']
        raw=feedback['historical_response_json'];previous=json.loads(raw)
        self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),feedback['historical_response_sha256'])
        self.assertEqual(plan['feedback_provenance']['historical_report_sha256'],
            '015525d49fc80b0b61479cc93db7849ec63923aae87bca3e7c247e1afffa14a7')
        diagnostic=feedback['diagnostic'];change=previous['changes'][0]
        self.assertEqual((diagnostic['code'],diagnostic['filename'],diagnostic['start_line'],diagnostic['end_line']),
            ('unchanged_region','main.py',11,11))
        self.assertEqual(change['region_id'],diagnostic['region_id'])
        self.assertFalse(diagnostic['batch_applied'])
        self.assertIn('exactly reproduces the selected source',diagnostic['message'])
        self.assertIn('offline',feedback['origin'])
        self.assertIn('archived and invalid',feedback['id_warning'])
        payload=plan['template']['normalized_payload']
        self.assertNotIn(change['region_id'],payload['format']['properties']['changes']['items']['properties']['region_id']['enum'])
        card=json.loads(payload['messages'][1]['content'])['selected_regions']['selected-region-1']
        self.assertEqual(change['new_lines'],card['selected_source_lines'])
        self.assertIn(json.dumps(raw,ensure_ascii=True),plan['feedback_suffix'])
        self.assertEqual(json.loads(payload['messages'][1]['content'])['task'],plan['request']['description'])

    def test_cosmetic_root_help_change_compiles_but_does_not_satisfy_statement_contract(self):
        import ast
        from alfha.review_python import python_notes
        from tests.test_review_python import report
        plan=read('evaluations/task_manager_search_statement_feedback_plan.json')
        context=json.loads(plan['template']['normalized_payload']['messages'][1]['content'])
        baseline='\n'.join(context['initial_file_lines']['main.py'])
        target=context['selected_regions']['selected-region-1']['selected_source_lines'][0]
        # Trusted fixture, not a repaired model candidate or executed CLI.
        cosmetic=baseline.replace(target,target[:-1]+", help='Descriptive text')",1)
        checked=python_notes(report({'main.py':cosmetic}))
        self.assertEqual(checked['python_validation']['status'],'passed_static_only')
        note=next(n for n in checked['notes'] if n['code']=='cli_option_on_root_and_subparser')
        self.assertEqual(note['root_registration_lines'],[11])
        self.assertEqual(note['subparser_registration_lines'],[15])
        self.assertIn('removing the parser.add_argument',note['correction_hint'])
        expected=ast.parse(baseline)
        main=next(n for n in expected.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        main.body.remove(next(n for n in main.body if n.lineno==11))
        self.assertNotEqual(ast.dump(expected,include_attributes=False),ast.dump(ast.parse(cosmetic),include_attributes=False))
        self.assertEqual(checked['implementation_correctness'],'not_verified')

    def test_semantic_feedback_changes_only_task_text_and_preserves_exact_acceptance(self):
        base=read('evaluations/task_manager_search_selected_statement_plan.json')
        plan=read('evaluations/task_manager_search_semantic_feedback_plan.json')
        expected=copy.deepcopy(base['template']);request=copy.deepcopy(base['request'])
        request['description']+=plan['feedback_suffix'];expected['request']=request
        context=json.loads(expected['normalized_payload']['messages'][1]['content']);context['task']=request['description']
        expected['normalized_payload']['messages'][1]['content']=json.dumps(context,ensure_ascii=True,indent=2)
        self.assertEqual(plan['template'],expected);self.assertEqual(plan['request'],request)
        for key in ('source_snapshot','protected_source_snapshots','selections','independent_static_acceptance',
                    'acceptance_path','acceptance_sha256','pending_cases_sha256','operation_budget','maximum_requests',
                    'retries','authorization','model','presentation','generation_profile','include_selected_source'):
            self.assertEqual(plan[key],base[key])
        self.assertFalse(any(plan['authorization'].values()))
        self.assertFalse(plan['feedback_cycle']['automatic_retry'])
        self.assertEqual(hashlib.sha256((ROOT/plan['task_path']).read_bytes()).hexdigest(),plan['task_sha256'])
        self.assertEqual(read(plan['task_path']),{'request':request,'selections':plan['selections']})

    def test_semantic_feedback_distinguishes_unapplied_candidate_from_current_source(self):
        plan=read('evaluations/task_manager_search_semantic_feedback_plan.json');feedback=plan['feedback']
        diagnostic=feedback['semantic_diagnostic']
        self.assertEqual(diagnostic['code'],'cli_option_on_root_and_subparser')
        self.assertEqual(diagnostic['root_registration_lines'],[11]);self.assertEqual(diagnostic['subparser_registration_lines'],[15])
        self.assertIn('removing the parser.add_argument',diagnostic['correction_hint'])
        self.assertIn('never applied',feedback['source_warning'])
        self.assertEqual(plan['feedback_provenance']['historical_report_sha256'],
            '744e40a133ae1c67af55d91dca6a45759c4e6afdeab30814497ef8d07157a3f2')
        payload=plan['template']['normalized_payload'];context=json.loads(payload['messages'][1]['content'])
        selected=context['selected_regions']['selected-region-1']['selected_source_lines'][0]
        self.assertNotIn('help=',selected)
        previous=json.loads(feedback['historical_response_json'])
        self.assertIn('help=',previous['changes'][0]['new_lines'][0])
        self.assertNotIn(previous['changes'][0]['region_id'],payload['format']['properties']['changes']['items']['properties']['region_id']['enum'])
        self.assertIn(json.dumps(feedback,ensure_ascii=True,indent=2),plan['feedback_suffix'])


if __name__=='__main__':unittest.main()
