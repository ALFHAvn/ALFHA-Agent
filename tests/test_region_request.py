"""Request bytes/schema only; no transport or generated-code execution."""
import json
import ast
import unittest
from pathlib import Path
from unittest.mock import patch

from git_checkpoints import SafetyError
import region_review as review
from region_request import build_region_request, scope_example
import test_region_review as region_fixtures


class RestockSummaryPreparationTests(unittest.TestCase):
    def test_consumer_ownership_scope_and_independent_expectations_are_fixed(self):
        import hashlib
        root=Path(__file__).resolve().parent.parent
        plan=json.loads((root/'evaluations/restock_summary_plan.json').read_bytes())
        task=json.loads((root/plan['task_path']).read_bytes())
        expected=json.loads((root/plan['acceptance_path']).read_bytes())
        previous=json.loads((root/'pilots/restock/acceptance.json').read_bytes())
        self.assertEqual(plan['request'],task['request'])
        self.assertEqual(task['selections'],[{'filename':'summary.py','start_line':4,'end_line':6}])
        self.assertEqual(task['request']['authorized_files'],
                         {'summary.py':['read','modify'],'restock.py':['read'],'README.md':['read']})
        self.assertEqual(plan['operation_budget'],6);self.assertEqual(plan['maximum_requests'],1)
        self.assertEqual(plan['retries'],0);self.assertEqual(plan['http_timeout_seconds'],180)
        self.assertFalse(any(plan['authorization'].values()))
        self.assertFalse(task['request']['validation_requirements']['docker_execution'])
        for path,pin in [('task_path','task_sha256'),('acceptance_path','acceptance_sha256')]:
            self.assertEqual(hashlib.sha256((root/plan[path]).read_bytes()).hexdigest(),plan[pin])
        self.assertEqual(expected['prior_acceptance_sha256'],hashlib.sha256((root/'pilots/restock/acceptance.json').read_bytes()).hexdigest())
        self.assertEqual(len(expected['tests']),8)
        for case,prior in zip(expected['tests'],previous['tests']):
            self.assertEqual(case['id'],prior['id']);self.assertEqual(case['args'][1:],prior['args'])
            self.assertEqual(case['dependency_expected'],prior['expected'])
            self.assertEqual(case['dependency_calls'],1)
            value=case['expected']
            self.assertEqual(set(value),{'request_id','line_count','total_units','cost_cents','needs_order'})
            self.assertEqual(value['request_id'],case['args'][0])
            self.assertEqual(value['line_count'],len(prior['expected']['shortages']))
            for name in ('total_units','cost_cents'):self.assertEqual(value[name],prior['expected'][name])
            self.assertIs(type(value['needs_order']),bool)
        cases={v['id']:v for v in expected['tests']}
        self.assertIs(cases['zero_cost']['expected']['needs_order'],True)
        self.assertEqual(cases['duplicate_sku']['expected']['line_count'],2)
        self.assertIs(cases['empty']['expected']['needs_order'],False)
        self.assertIn('Do NOT return the planner dictionary unchanged',task['request']['description'])
        self.assertTrue((root/'pilots/restock_summary/summary.py').read_text().startswith('from restock import plan_restock\n'))


class RestockPreparationTests(unittest.TestCase):
    def test_frozen_task_has_explicit_output_ownership_and_no_execution_authority(self):
        import hashlib
        root=Path(__file__).resolve().parent.parent
        plan=json.loads((root/'evaluations/restock_plan.json').read_bytes())
        task=json.loads((root/plan['task_path']).read_bytes())
        acceptance=json.loads((root/plan['acceptance_path']).read_bytes())
        self.assertEqual(task['request'],plan['request'])
        self.assertEqual(task['selections'],[{'filename':'restock.py','start_line':1,'end_line':3}])
        self.assertEqual(task['request']['authorized_files'],{'restock.py':['read','modify'],'README.md':['read']})
        self.assertEqual(plan['maximum_requests'],1);self.assertEqual(plan['retries'],0)
        self.assertEqual(plan['operation_budget'],6);self.assertEqual(plan['http_timeout_seconds'],180)
        self.assertFalse(any(plan['authorization'].values()))
        self.assertFalse(task['request']['validation_requirements']['docker_execution'])
        self.assertIn('You own the construction of ALL output containers and fields',task['request']['description'])
        self.assertIn('raise NotImplementedError',(root/'pilots/restock/restock.py').read_text())
        for field,hash_field in [('task_path','task_sha256'),('acceptance_path','acceptance_sha256')]:
            self.assertEqual(hashlib.sha256((root/plan[field]).read_bytes()).hexdigest(),plan[hash_field])
        cases={case['id']:case for case in acceptance['tests']}
        self.assertEqual(set(cases),{'empty','sufficient','exact','one','mixed','duplicate_sku','zero_cost','zero_target'})
        self.assertEqual(cases['mixed']['expected'],{'shortages':[{'sku':'B','units':2},{'sku':'A','units':3}],'total_units':5,'cost_cents':43})
        self.assertEqual(cases['duplicate_sku']['expected']['shortages'],[{'sku':'x','units':2},{'sku':'x','units':1}])
        self.assertEqual(cases['zero_cost']['expected']['total_units'],3)
        self.assertEqual(cases['zero_cost']['expected']['cost_cents'],0)
        for case in cases.values():
            self.assertEqual(set(case['expected']),{'shortages','total_units','cost_cents'})


class RegionRequestTests(unittest.TestCase):
    def test_receipt_clean_coder_plan_changes_model_identity_only(self):
        import copy,hashlib
        from coding_workflow import MODEL
        root=Path(__file__).resolve().parent.parent
        before=json.loads((root/'evaluations/order_receipt_plan.json').read_bytes())
        plan=json.loads((root/'evaluations/order_receipt_coder_plan.json').read_bytes())
        self.assertEqual(plan['model'],'qwen2.5-coder:3b-instruct-q4_K_M')
        self.assertEqual(MODEL,'qwen3:4b')
        expected=copy.deepcopy(before['template'])
        expected['expected_model_digest']='f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225'
        expected['normalized_payload']['model']=plan['model']
        if 'model' in expected:expected['model']=plan['model']
        self.assertEqual(plan['template'],expected)
        self.assertEqual(plan['template']['normalized_payload']['messages'],before['template']['normalized_payload']['messages'])
        for key in ('request','selections','task_path','task_sha256','acceptance_path','acceptance_sha256',
                    'protected_source_snapshots','maximum_requests','retries','operation_budget','http_timeout_seconds',
                    'authorization','generation_profile','presentation','include_selected_source','implementation_checklist',
                    'known_functional_blocker','functional_scope_if_later_supported'):
            self.assertEqual(plan[key],before[key])
        self.assertEqual(plan['maximum_requests'],1);self.assertEqual(plan['retries'],0)
        self.assertFalse(any(plan['authorization'].values()));self.assertNotIn('feedback',plan)
        self.assertEqual(hashlib.sha256((root/plan['task_path']).read_bytes()).hexdigest(),plan['task_sha256'])

    def receipt_handle(self, task_name='task.json'):
        from git_checkpoints import _git
        from tests.test_order_quote_profile import source_text
        fixture=Path(__file__).resolve().parent.parent/'pilots/order_receipt'
        for name in ('receipt.py','README.md'):(self.root/name).write_bytes((fixture/name).read_bytes())
        (self.root/'pricing.py').write_bytes(source_text().encode())  # Retained dependency as text only.
        _git(self.root,'add','receipt.py','pricing.py','README.md')
        _git(self.root,'commit','--quiet','--allow-empty','-m','Offline receipt fixture')
        task=json.loads((fixture/task_name).read_bytes());task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections']);self.reports.append(handle.report_path)
        return handle

    def test_receipt_feedback_changes_only_task_text_and_preserves_acceptance(self):
        import copy,hashlib
        root=Path(__file__).resolve().parent.parent
        before=json.loads((root/'evaluations/order_receipt_plan.json').read_bytes())
        plan=json.loads((root/'evaluations/order_receipt_feedback_plan.json').read_bytes())
        request=copy.deepcopy(before['request']);request['description']+=plan['feedback_suffix']
        self.assertEqual(plan['request'],request)
        expected=copy.deepcopy(before['template']);expected['request']=request
        context=json.loads(expected['normalized_payload']['messages'][1]['content']);context['task']=request['description']
        expected['normalized_payload']['messages'][1]['content']=json.dumps(context,ensure_ascii=True,indent=2)
        self.assertEqual(plan['template'],expected)
        for key in ('selections','acceptance_path','acceptance_sha256','protected_source_snapshots','model',
                    'operation_budget','maximum_requests','retries','authorization','generation_profile',
                    'presentation','include_selected_source','implementation_checklist','http_timeout_seconds',
                    'known_functional_blocker','functional_scope_if_later_supported'):
            self.assertEqual(plan[key],before[key])
        self.assertFalse(any(plan['authorization'].values()))
        self.assertFalse(plan['feedback_cycle']['automatic_retry']);self.assertFalse(plan['feedback_cycle']['unrestricted_loop'])
        self.assertEqual(plan['feedback_cycle']['maximum_fresh_requests'],1)
        self.assertEqual(hashlib.sha256((root/plan['task_path']).read_bytes()).hexdigest(),plan['task_sha256'])
        feedback=plan['feedback'];raw=feedback['historical_response_json']
        self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),feedback['historical_response_sha256'])
        lines=json.loads(raw)['changes'][0]['new_lines']
        baseline=(root/'pilots/order_receipt/receipt.py').read_text()
        candidate=baseline.replace('\n'.join(baseline.split('\n')[3:6]),'\n'.join(lines))
        self.assertEqual(hashlib.sha256(candidate.encode()).hexdigest(),feedback['failed_candidate_sha256'])
        self.assertEqual(feedback['diagnostic']['filename'],'receipt.py');self.assertEqual(feedback['diagnostic']['line'],16)

    def test_receipt_feedback_archived_proposal_cannot_stage(self):
        from git_checkpoints import _source_snapshot
        root=Path(__file__).resolve().parent.parent
        plan=json.loads((root/'evaluations/order_receipt_feedback_plan.json').read_bytes())
        handle=self.receipt_handle('feedback_task.json');before=_source_snapshot(self.root)
        result=handle.stage(plan['feedback']['historical_response_json'])
        self.assertFalse(result['ready_for_human_review']);self.assertEqual(result['combined_diff'],'')
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_receipt_feedback_fresh_id_mock_can_stage_without_execution(self):
        from git_checkpoints import _source_snapshot
        handle=self.receipt_handle('feedback_task.json');before=_source_snapshot(self.root)
        built=build_region_request(handle,generation_profile='bounded-direct',presentation='function-focused-v1',implementation_checklist=True)
        self.assertEqual(built['model_requests'],0);self.assertFalse(built['authorization_granted'])
        rid=next(iter(handle.preview()['regions']))
        self.assertEqual(built['payload']['format']['properties']['changes']['items']['properties']['region_id']['enum'],[rid])
        lines=['def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):',
               '    quote = price_order(lines, discount_cents, shipping_cents, free_shipping_cents)',
               "    return {'order_id': order_id, 'units': quote['units'], 'net_cents': quote['subtotal_cents'] - quote['discount_cents'], 'shipping_cents': quote['shipping_cents'], 'total_cents': quote['total_cents'], 'shipping_charged': quote['shipping_cents'] > 0}"]
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review']);self.assertEqual(result['budget_used'],1)
        self.assertNotEqual(result['functional_correctness'],'passed')
        compile(result['final_files']['receipt.py'],'<never-executed-feedback-mock>','exec')
        for name in ('pricing.py','README.md'):self.assertEqual(result['final_files'][name],result['inspected_files'][name])
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_receipt_whole_function_mock_preserves_import_and_dependency(self):
        from git_checkpoints import _source_snapshot
        from evaluations.functional_validation import validate_source
        handle=self.receipt_handle();before=_source_snapshot(self.root)
        prepared=build_region_request(handle,generation_profile='bounded-direct',presentation='function-focused-v1',implementation_checklist=True)
        self.assertFalse(prepared['authorization_granted'])
        rid=next(iter(handle.preview()['regions']))
        # Trusted mock text only: never execute the consumer or dependency.
        lines=['def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):',
               '    quote = price_order(lines, discount_cents, shipping_cents, free_shipping_cents)',
               "    return {'order_id': order_id, 'units': quote['units'], 'net_cents': quote['subtotal_cents'] - quote['discount_cents'], 'shipping_cents': quote['shipping_cents'], 'total_cents': quote['total_cents'], 'shipping_charged': quote['shipping_cents'] > 0}"]
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review']);self.assertEqual(result['budget_used'],1)
        self.assertNotEqual(result['functional_correctness'],'passed')
        for name in ('pricing.py','README.md'):self.assertEqual(result['final_files'][name],result['inspected_files'][name])
        self.assertTrue(result['final_files']['receipt.py'].startswith('from pricing import price_order\n\n\n'))
        compile(result['final_files']['receipt.py'],'<never-invoked-mock>','exec')
        checks=validate_source(result['final_files']['receipt.py'],{'function':'make_receipt','parameters':['order_id','lines','discount_cents','shipping_cents','free_shipping_cents']})
        self.assertFalse(checks['static_policy_passed'])  # Never treat module composition as authorized pure execution.
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_receipt_mixed_readonly_attack_rejected_atomically(self):
        from git_checkpoints import _source_snapshot
        handle=self.receipt_handle();before=_source_snapshot(self.root);rid=next(iter(handle.preview()['regions']))
        result=handle.stage(json.dumps({'version':3,'changes':[
            {'operation':'replace_region','region_id':rid,'new_lines':['def make_receipt(order_id, lines, discount_cents, shipping_cents, free_shipping_cents):','    return {}']},
            {'operation':'replace_region','region_id':'pricing.py','new_lines':['pass']}]}))
        self.assertFalse(result['ready_for_human_review']);self.assertEqual(result['combined_diff'],'')
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_receipt_fixed_contract_and_existing_pricing_expectations(self):
        root=Path(__file__).resolve().parent.parent
        data=json.loads((root/'pilots/order_receipt/acceptance.json').read_bytes())
        previous={v['id']:v for v in json.loads((root/'pilots/order_quote/acceptance.json').read_bytes())['tests']}
        self.assertEqual(len(data['tests']),8)
        for vector in data['tests']:
            quote=previous[vector['id']]['expected'];expected=vector['expected']
            self.assertEqual(vector['dependency_expected'],quote);self.assertEqual(vector['dependency_calls'],1)
            self.assertEqual(vector['args'][1:],previous[vector['id']]['args'])
            self.assertTrue(vector['preserve_inputs']);self.assertTrue(vector['preserve_dependency_result'])
            self.assertEqual(set(expected),{'order_id','units','net_cents','shipping_cents','total_cents','shipping_charged'})
            self.assertEqual(expected['order_id'],vector['args'][0])
            self.assertEqual(expected['net_cents'],quote['subtotal_cents']-quote['discount_cents'])
            self.assertIs(type(expected['shipping_charged']),bool)
            self.assertEqual(expected['shipping_charged'],quote['shipping_cents']>0)
        self.assertFalse(data['execution_authorized'])

    def quote_handle(self):
        from git_checkpoints import _git
        fixture=Path(__file__).resolve().parent.parent/'pilots/order_quote'
        for name in ('pricing.py','README.md'):
            (self.root/name).write_bytes((fixture/name).read_bytes())
        _git(self.root,'add','pricing.py','README.md')
        _git(self.root,'commit','--quiet','--allow-empty','-m','Offline order quote fixture')
        task=json.loads((fixture/'task.json').read_bytes())
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_quote_full_function_mock_is_scoped_not_functional_evidence(self):
        from git_checkpoints import _source_snapshot
        handle=self.quote_handle();before=_source_snapshot(self.root)
        built=build_region_request(handle,generation_profile='bounded-direct',
            presentation='function-focused-v1',implementation_checklist=True)
        self.assertFalse(built['authorization_granted']);self.assertEqual(built['model_requests'],0)
        rid=next(iter(handle.preview()['regions']))
        # Deliberately incomplete semantic result: tests only the edit transport.
        lines=['def price_order(lines, discount_cents, shipping_cents, free_shipping_cents):',
               "    return {'units': 0, 'subtotal_cents': 0, 'discount_cents': 0, 'shipping_cents': 0, 'total_cents': 0}"]
        result=handle.stage(json.dumps({'version':3,'changes':[
            {'operation':'replace_region','region_id':rid,'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review']);self.assertEqual(result['budget_used'],1)
        self.assertNotEqual(result['functional_correctness'],'passed')
        compile(result['final_files']['pricing.py'],'<never-executed-mock>','exec')
        self.assertEqual(result['final_files']['README.md'],result['inspected_files']['README.md'])
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_quote_readonly_and_embedded_newline_proposals_rejected(self):
        from git_checkpoints import _source_snapshot
        for attack in ('readonly','newline'):
            handle=self.quote_handle();before=_source_snapshot(self.root)
            rid=next(iter(handle.preview()['regions']))
            change={'operation':'replace_region','region_id':rid,'new_lines':['return 0\nreturn 1']}
            if attack=='readonly':change['region_id']='README.md'
            result=handle.stage(json.dumps({'version':3,'changes':[change]}))
            self.assertFalse(result['ready_for_human_review']);self.assertEqual(result['combined_diff'],'')
            self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def test_quote_fixed_expectations_cover_computation_boundaries(self):
        fixture=Path(__file__).resolve().parent.parent/'pilots/order_quote'
        data=json.loads((fixture/'acceptance.json').read_bytes())
        self.assertEqual(len(data['tests']),12)
        self.assertEqual(len({v['id'] for v in data['tests']}),12)
        for vector in data['tests']:
            lines,discount,shipping,threshold=vector['args'];expected=vector['expected']
            self.assertTrue(vector['preserve_inputs'])
            self.assertEqual(set(expected),{'units','subtotal_cents','discount_cents','shipping_cents','total_cents'})
            self.assertTrue(all(type(v) is int and v>=0 for v in expected.values()))
            self.assertEqual(expected['units'],sum(row['quantity'] for row in lines))
            self.assertEqual(expected['subtotal_cents'],sum(row['unit_cents']*row['quantity'] for row in lines))
            self.assertEqual(expected['discount_cents'],min(discount,expected['subtotal_cents']))
            net=expected['subtotal_cents']-expected['discount_cents']
            self.assertEqual(expected['shipping_cents'],0 if expected['units']==0 or net>=threshold else shipping)
            self.assertEqual(expected['total_cents'],net+expected['shipping_cents'])
        self.assertFalse(data['candidate_execution_authorized'])

    def complete_noop_handle(self):
        from pathlib import Path
        from git_checkpoints import _git
        from tests.test_task_manager_rename_profile import files
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/complete_noop'
        task=json.loads((fixture/'task.json').read_bytes())
        baseline=files();baseline['README.md']=(fixture.parent/'rename/README.md').read_text()
        for name,text in baseline.items():(self.root/name).write_bytes(text.encode())
        _git(self.root,'add','storage.py','main.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','--allow-empty','-m','Trusted accepted rename baseline')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_complete_noop_mock_preserves_existing_project_and_rename(self):
        from git_checkpoints import _source_snapshot
        handle=self.complete_noop_handle();before=_source_snapshot(self.root)
        prepared=build_region_request(handle,generation_profile='bounded-direct',
            include_selected_source=True,implementation_checklist=True)
        selected=next(iter(json.loads(prepared['payload']['messages'][1]['content'])['selected_regions'].values()))
        old=["            task['completed'] = True",'            save_tasks(path, tasks)','            return True']
        self.assertEqual(selected['selected_source_lines'],old)
        replacement=["            if task['completed']:",'                return True',*old]
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':next(iter(handle.preview()['regions'])),'new_lines':replacement}]}))
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['final_files']['storage.py'],result['inspected_files']['storage.py'].replace('\n'.join(old),'\n'.join(replacement),1))
        compile(result['final_files']['storage.py'],'<trusted-complete-noop-mock>','exec',dont_inherit=True)
        for name in ('main.py','README.md'):
            self.assertEqual(result['final_files'][name],result['inspected_files'][name])
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])
        self.assertEqual(result['budget_used'],1);self.assertFalse(prepared['authorization_granted'])

    def test_complete_noop_structural_readiness_is_not_persistence_evidence(self):
        from git_checkpoints import _source_snapshot
        handle=self.complete_noop_handle();before=_source_snapshot(self.root)
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':next(iter(handle.preview()['regions'])),'new_lines':['            return True']}]}))
        # A plausible historical omission still passes syntax; never treat this as functional success.
        self.assertTrue(result['ready_for_human_review'])
        function=next(n for n in ast.parse(result['final_files']['storage.py']).body
                      if isinstance(n,ast.FunctionDef) and n.name=='complete_task')
        self.assertFalse(any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='save_tasks'
                             for n in ast.walk(function)))
        self.assertNotEqual(result['functional_correctness'],'passed')
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def rename_handle(self):
        from pathlib import Path
        from git_checkpoints import _git
        fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/rename'
        task=json.loads((fixture/'task.json').read_bytes())
        for name in ('storage.py','main.py','README.md'):
            (self.root/name).write_bytes((fixture/name).read_bytes())
        _git(self.root,'add','storage.py','main.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','--allow-empty','-m','Trusted rename API and CLI scaffold')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_rename_matching_case_mock_preserves_source_and_readonly_cli(self):
        from git_checkpoints import _source_snapshot
        handle=self.rename_handle();before=_source_snapshot(self.root)
        prepared=build_region_request(handle,generation_profile='bounded-direct',
            include_selected_source=True,implementation_checklist=True)
        context=json.loads(prepared['payload']['messages'][1]['content'])
        selected=next(iter(context['selected_regions'].values()))
        self.assertEqual(selected['selected_source_lines'],['            raise NotImplementedError()'])
        self.assertEqual({v['filename'] for v in context['selected_regions'].values()},{'storage.py'})
        # Trusted mocked response only; do not call any storage or CLI function.
        lines=["            if task['title'] == title:",'                return True',
               "            task['title'] = title",'            save_tasks(path, tasks)','            return True']
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':next(iter(handle.preview()['regions'])),'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review'])
        expected=result['inspected_files']['storage.py'].replace('            raise NotImplementedError()', '\n'.join(lines))
        self.assertEqual(result['final_files']['storage.py'],expected)
        for name in ('main.py','README.md'):
            self.assertEqual(result['final_files'][name],result['inspected_files'][name])
        compile(expected,'<trusted-rename-mock>','exec',dont_inherit=True)
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])
        self.assertEqual(result['budget_used'],1);self.assertFalse(prepared['authorization_granted'])

    def test_rename_readonly_attack_and_literal_newline_batch_rejected(self):
        from git_checkpoints import _source_snapshot
        for bad in ({'operation':'replace_region','region_id':'main.py','new_lines':['pass']},
                    {'operation':'replace_region','region_id':'CURRENT','new_lines':['            return True\n            return False']}):
            handle=self.rename_handle();before=_source_snapshot(self.root);rid=next(iter(handle.preview()['regions']))
            if bad['region_id']=='CURRENT':bad['region_id']=rid
            result=handle.stage(json.dumps({'version':3,'changes':[bad]}))
            self.assertFalse(result['ready_for_human_review']);self.assertEqual(result['combined_diff'],'')
            self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def allocator_handle(self):
        from pathlib import Path
        from git_checkpoints import _git
        fixture=Path(__file__).resolve().parent.parent/'pilots/capacity_allocator'
        task=json.loads((fixture/'task.json').read_bytes())
        for name in ('allocator.py','README.md'):
            (self.root/name).write_bytes((fixture/name).read_bytes())
        _git(self.root,'add','allocator.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','--allow-empty','-m','Trusted capacity allocator scaffold')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_allocator_computation_mock_preserves_readonly_scaffold_and_source(self):
        from git_checkpoints import _source_snapshot
        from evaluations.functional_validation import validate_source
        handle=self.allocator_handle();before=_source_snapshot(self.root)
        prepared=build_region_request(handle,generation_profile='bounded-direct',
            include_selected_source=True,implementation_checklist=True)
        context=json.loads(prepared['payload']['messages'][1]['content'])
        selected=next(iter(context['selected_regions'].values()))
        self.assertEqual(selected['selected_source_lines'],['    raise NotImplementedError()'])
        self.assertEqual((selected['start_line'],selected['end_line']),(5,5))
        self.assertNotIn('whole_module_function',selected.values())
        lines=['    for capacity in capacities:', '        assigned = min(capacity, remaining)',
               '        allocations.append(assigned)', '        remaining -= assigned']
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':next(iter(handle.preview()['regions'])),'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review'])
        source=result['final_files']['allocator.py'];baseline=result['inspected_files']['allocator.py']
        self.assertEqual(source,baseline.replace('    raise NotImplementedError()', '\n'.join(lines)))
        compile(source,'<trusted-allocator-mock>','exec',dont_inherit=True)  # No invocation.
        self.assertTrue(validate_source(source,{'function':'allocate_capacity',
            'parameters':['capacities','demand']})['static_policy_passed'])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded']);self.assertEqual(result['budget_used'],1)
        self.assertFalse(prepared['authorization_granted'])

    def test_allocator_mixed_batch_rejects_unauthorized_region_atomically(self):
        from git_checkpoints import _source_snapshot
        handle=self.allocator_handle();before=_source_snapshot(self.root)
        rid=next(iter(handle.preview()['regions']))
        result=handle.stage(json.dumps({'version':3,'changes':[
            {'operation':'replace_region','region_id':rid,'new_lines':['    remaining = 0']},
            {'operation':'replace_region','region_id':'unauthorized-readme-region','new_lines':['changed']}]}))
        self.assertFalse(result['ready_for_human_review']);self.assertEqual(result['combined_diff'],'')
        self.assertEqual(_source_snapshot(self.root),before);self.assertTrue(result['workspace_discarded'])

    def shipment_handle(self, task_name="task.json"):
        from pathlib import Path
        from git_checkpoints import _git
        fixture=Path(__file__).resolve().parent.parent/'pilots/shipment_summary'
        task=json.loads((fixture/task_name).read_bytes())
        for name in ('shipment.py','README.md'):
            (self.root/name).write_bytes((fixture/name).read_bytes())
        _git(self.root,'add','shipment.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','--allow-empty','-m','Trusted shipment scaffold')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_shipment_feedback_preserves_authorization_and_fixed_acceptance(self):
        from pathlib import Path
        import copy,hashlib
        fixture=Path(__file__).resolve().parent.parent/'pilots/shipment_summary'
        original=json.loads((fixture/'task.json').read_bytes())
        correction=json.loads((fixture/'feedback_task.json').read_bytes())
        basis=json.loads((fixture/'feedback_basis.json').read_bytes())
        comparable=copy.deepcopy(correction)
        comparable['request']['description']=original['request']['description']
        self.assertEqual(comparable,original)
        self.assertEqual(correction['request']['description'],original['request']['description']+basis['feedback_suffix'])
        self.assertEqual(hashlib.sha256((fixture/'acceptance.json').read_bytes()).hexdigest(),basis['acceptance_sha256'])
        handle=self.shipment_handle('feedback_task.json')
        prepared=build_region_request(handle,generation_profile='bounded-direct',
            presentation='function-focused-v1',implementation_checklist=True)
        context=json.loads(prepared['payload']['messages'][1]['content'])
        region=next(iter(context['selected_regions'].values()))
        self.assertEqual(region['selected_source_lines'],['def summarize_shipments(records):','    raise NotImplementedError()'])
        self.assertIn('without initializing them',context['task'])
        self.assertNotIn("accepted_batches += 1",context['task'])
        self.assertFalse(prepared['authorization_granted']);self.assertEqual(prepared['model_requests'],0)
        handle.cancel()

    def test_shipment_checklist_is_untrusted_and_acceptance_stays_outside_payload(self):
        handle=self.shipment_handle()
        built=build_region_request(handle,generation_profile='bounded-direct',
            presentation='function-focused-v1',implementation_checklist=True)
        context=json.loads(built['payload']['messages'][1]['content'])
        card=next(iter(context['selected_regions'].values()))
        self.assertEqual(card['declaration'],'def summarize_shipments(records):')
        self.assertIn('implementation_checklist',built['payload']['format']['properties'])
        self.assertNotIn('1000000000000',json.dumps(built['payload']))
        self.assertFalse(built['authorization_granted'])
        handle.cancel()

    def test_shipment_trusted_mock_stages_without_executing_or_changing_source(self):
        from git_checkpoints import _source_snapshot
        from evaluations.functional_validation import validate_source
        handle=self.shipment_handle();before=_source_snapshot(self.root)
        lines=['def summarize_shipments(records):','    batches = 0','    units = 0','    weight = 0',
            '    for record in records:',"        if record['accepted']:",'            batches += 1',
            "            units += record['units']","            weight += record['units'] * record['unit_weight']",
            "    return {'accepted_batches': batches, 'accepted_units': units, 'accepted_weight': weight}"]
        rid=next(iter(handle.preview()['regions']))
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':rid,'new_lines':lines}]}))
        self.assertTrue(result['ready_for_human_review'])
        source=result['final_files']['shipment.py'];compile(source,'<trusted-mock>','exec')
        contract={'function':'summarize_shipments','parameters':['records']}
        self.assertTrue(validate_source(source,contract)['static_policy_passed'])
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertTrue(result['workspace_discarded']);self.assertEqual(result['budget_used'],1)
        # Policy/compilation are insufficient: a missing computation/return can still pass.
        incomplete='def summarize_shipments(records):\n    total = 0\n'
        self.assertTrue(validate_source(incomplete,contract)['static_policy_passed'])
        self.assertFalse(validate_source(source+'print(1)\n',contract)['static_policy_passed'])

    def counter_handle(self):
        from pathlib import Path
        from git_checkpoints import _git
        root=Path(__file__).resolve().parent.parent
        task=json.loads((root/'pilots/word_counter/task.json').read_bytes())
        (self.root/'count_words.py').write_bytes(
            (root/'evaluations/functional_cases/count_words.py').read_text(encoding='utf-8').encode())
        (self.root/'README.md').write_bytes(b'Read-only localized repair context\n')
        _git(self.root,'add','count_words.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','--allow-empty','-m','Trusted existing token-count bug')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle

    def test_counter_selected_line_mock_preserves_api_and_uses_existing_grader(self):
        from git_checkpoints import _source_snapshot
        from evaluations import functional_harness as harness
        handle=self.counter_handle();before=_source_snapshot(self.root)
        prepared=build_region_request(handle,generation_profile='bounded-direct',include_selected_source=True)
        context=json.loads(prepared['payload']['messages'][1]['content'])
        selected=next(iter(context['selected_regions'].values()))
        self.assertEqual((selected['start_line'],selected['end_line']),(4,4))
        self.assertEqual(selected['selected_source_lines'],['        counts[word] = 1'])
        rid=next(iter(handle.preview()['regions']))
        # Trusted mock only, not model success; never invoke count_words.
        proposal={'version':3,'changes':[{'operation':'replace_region','region_id':rid,
                  'new_lines':['        counts[word] = counts.get(word, 0) + 1']}]}
        result=handle.stage(json.dumps(proposal));self.assertTrue(result['ready_for_human_review'])
        text=result['final_files']['count_words.py'];tree=ast.parse(text)
        compile(tree,'<trusted-counter-mock>','exec',dont_inherit=True)  # No execution.
        baseline=result['inspected_files']['count_words.py'].split('\n');lines=text.split('\n')
        self.assertEqual(lines[:3],baseline[:3]);self.assertEqual(lines[4:],baseline[4:])
        self.assertEqual(result['final_files']['README.md'],result['inspected_files']['README.md'])
        request=harness.make_request('count_words',text)
        self.assertEqual(len(request['vectors']),6)
        self.assertTrue(all(set(vector)=={'args'} for vector in request['vectors']))
        self.assertEqual(_source_snapshot(self.root),before)
        self.assertEqual(result['budget_used'],1);self.assertEqual(result['model_requests'],0)
        self.assertTrue(result['workspace_discarded'])

    def test_counter_noop_and_embedded_newline_rejected_without_changes(self):
        from git_checkpoints import _source_snapshot
        for replacement,code in ((['        counts[word] = 1'],'unchanged_region'),
                (['        counts[word] = 1\n        print(word)'],'invalid_line_array')):
            with self.subTest(code=code):
                handle=self.counter_handle();before=_source_snapshot(self.root)
                result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
                    'region_id':next(iter(handle.preview()['regions'])),'new_lines':replacement}]}))
                self.assertFalse(result['ready_for_human_review'])
                self.assertEqual(result['resolution']['diagnostic']['code'],code)
                self.assertEqual(result['combined_diff'],'')
                self.assertEqual(_source_snapshot(self.root),before)
                self.assertTrue(result['workspace_discarded'])

    def test_counter_preserves_six_canonical_vectors_without_policy_extension(self):
        from pathlib import Path
        from evaluations.functional_harness import task_by_id
        root=Path(__file__).resolve().parent.parent
        acceptance=json.loads((root/'pilots/word_counter/acceptance.json').read_bytes())
        self.assertEqual(acceptance['functional_task'],task_by_id('count_words'))
        self.assertTrue(all(value is False for value in acceptance['authorization'].values()))

    def stats_handle(self):
        from pathlib import Path
        from git_checkpoints import _git
        root=Path(__file__).resolve().parent.parent
        task=json.loads((root/'pilots/task_manager/stats_task.json').read_bytes())
        for name in ('main.py','storage.py'):
            (self.root/name).write_bytes((root/'pilots/task_manager'/name).read_text(encoding='utf-8').encode('utf-8'))
        (self.root/'README.md').write_text('Trusted context only\n',encoding='utf-8')
        _git(self.root,'add','main.py','storage.py','README.md')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','-m','Trusted stats preparation fixture')
        task['request']['source_repository']=str(self.root)
        handle=review.open_region_review(task['request'],task['selections'])
        self.reports.append(handle.report_path)
        return handle,task

    def test_stats_preparation_has_one_complete_function_and_readonly_storage(self):
        handle,task=self.stats_handle()
        prepared=build_region_request(handle,generation_profile='bounded-direct',
            presentation='function-focused-v1',implementation_checklist=True,
            model='qwen2.5-coder:3b-instruct-q4_K_M')
        context=json.loads(prepared['payload']['messages'][1]['content'])
        self.assertEqual(set(context['initial_file_lines']),{'main.py','storage.py','README.md'})
        self.assertEqual(context['authorized_files']['storage.py'],['read'])
        self.assertEqual(context['required_changed_files'],['main.py'])
        regions=context['selected_regions'];self.assertEqual(len(regions),1)
        selected=next(iter(regions.values()))
        self.assertEqual(selected['declaration'],'def main(argv=None):')
        self.assertEqual((selected['start_line'],selected['end_line']),(8,33))
        self.assertEqual(prepared['payload']['format']['properties']['changes']['maxItems'],1)
        self.assertIn('The changes array limit is 1.',prepared['payload']['messages'][0]['content'])
        self.assertIn('complete replacement for a region in one change',prepared['payload']['messages'][0]['content'])
        self.assertIn('load_tasks',context['task'])
        self.assertIn('No helpers',context['task'])
        self.assertFalse(prepared['authorization_granted'])
        self.assertEqual(handle.report()['model_requests'],0)

    def test_stats_unchanged_function_is_not_a_completed_feature(self):
        from git_checkpoints import _source_snapshot
        handle,task=self.stats_handle();before=_source_snapshot(self.root)
        rid,region=next(iter(handle.preview()['regions'].items()))
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region',
            'region_id':rid,'new_lines':region['old_lines']}]}))
        self.assertFalse(result['ready_for_human_review'])
        self.assertEqual(result['resolution']['diagnostic']['code'],'unchanged_region')
        self.assertTrue(result['workspace_discarded'])
        self.assertEqual(_source_snapshot(self.root),before)

    def test_checklist_request_is_opt_in_and_preserves_edit_limits_context_and_settings(self):
        handle=self.open();direct=build_region_request(handle,generation_profile='bounded-direct')
        self.assertEqual(direct,build_region_request(handle,generation_profile='bounded-direct',implementation_checklist=False))
        planned=build_region_request(handle,generation_profile='bounded-direct',implementation_checklist=True)
        self.assertEqual(direct['payload']['messages'][1],planned['payload']['messages'][1])
        self.assertEqual(direct['payload']['options'],planned['payload']['options'])
        self.assertEqual(direct['payload']['format']['properties']['changes'],planned['payload']['format']['properties']['changes'])
        self.assertEqual(set(planned['payload']['format']['required']),{'version','implementation_checklist','changes'})
        self.assertIn('implementation-checklist-v1',planned['prompt_version'])
        self.assertFalse(planned['authorization_granted']);self.assertFalse(handle.report()['consumed'])
        for value in (None,1,'true'):
            with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct',implementation_checklist=value)

    def test_checklist_response_is_bounded_strict_and_extracted_as_data_only(self):
        import copy
        from alfha.region_response import validate_region_response,RegionResponseError,CHECKLIST_FIELDS
        plan={'signature':'f(x)',**{key:['Proposed operation, not verified'] for key in CHECKLIST_FIELDS}}
        proposal={'version':3,'implementation_checklist':plan,'changes':[]}
        def response(doc):
            return {'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':50,
                    'message':{'role':'assistant','content':json.dumps(doc)}}
        with patch('builtins.exec',side_effect=AssertionError('No plan execution')):
            checked=validate_region_response(response(proposal),model='qwen3:4b',generation_profile='bounded-direct',implementation_checklist=True)
        self.assertEqual(json.loads(checked['text']),{'version':3,'changes':[]})  # Operation validity is still the stager's job.
        self.assertEqual(checked['implementation_checklist'],plan)
        self.assertEqual(json.loads(checked['raw_response']['message']['content']),proposal)
        for mutate in (lambda p:p.pop('signature'),lambda p:p.update(acceptance=True),lambda p:p.update(signature=' '),
                       lambda p:p.update(required_operations=[]),lambda p:p.update(required_operations=['x']*9),
                       lambda p:p.update(required_operations=[True]),lambda p:p.update(signature='ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â©'*151)):
            doc=copy.deepcopy(proposal);mutate(doc['implementation_checklist'])
            with self.assertRaises(RegionResponseError):validate_region_response(response(doc),model='qwen3:4b',generation_profile='bounded-direct',implementation_checklist=True)
        with self.assertRaises(RegionResponseError):validate_region_response(response(proposal),model='qwen3:4b',generation_profile='bounded-direct')
        no_plan={'version':3,'changes':[]}
        with self.assertRaises(RegionResponseError):validate_region_response(response(no_plan),model='qwen3:4b',generation_profile='bounded-direct',implementation_checklist=True)
        doc=copy.deepcopy(proposal);doc['acceptance']={'passed':True}
        with self.assertRaises(RegionResponseError):validate_region_response(response(doc),model='qwen3:4b',generation_profile='bounded-direct',implementation_checklist=True)

    def test_installed_sdk_preserves_empty_replacement_schema_and_mock_response(self):
        import httpx
        from ollama import Client
        from alfha.region_response import validate_region_response
        for replacement in ([],['']):
            handle=self.open();before=handle.report()
            prepared=build_region_request(handle,generation_profile='bounded-direct',include_selected_source=True)
            payload=prepared['payload'];captured=[]
            item=payload['format']['properties']['changes']['items']['properties']['new_lines']
            self.assertEqual(item['type'],'array')
            self.assertNotIn('minItems',item)
            self.assertEqual(payload['format']['properties']['changes']['minItems'],1)
            proposal={'version':3,'changes':[{'operation':'replace_region','region_id':rid,'new_lines':replacement}
                for rid in handle.preview()['regions']]}
            def response(request):
                captured.append(json.loads(request.content))
                return httpx.Response(200,json={'model':'qwen3:4b','done':True,'done_reason':'stop','eval_count':20,
                    'message':{'role':'assistant','content':json.dumps(proposal)}})
            client=Client(host='http://127.0.0.1:11434',transport=httpx.MockTransport(response),
                          trust_env=False,timeout=180,headers={'Authorization':'ALFHA-OFFLINE-MOCK'})
            try:returned=client.chat(**payload).model_dump(mode='json')
            finally:client.close()
            expected=json.loads(json.dumps(payload));expected['tools']=[]
            self.assertEqual(captured,[expected])  # SDK adds empty tools, not a schema minimum.
            self.assertEqual(captured[0]['format'],payload['format'])
            verified=validate_region_response(returned,model='qwen3:4b',generation_profile='bounded-direct')
            self.assertEqual(json.loads(verified['text']),proposal)
            self.assertEqual(handle.report(),before)
            staged=handle.stage(verified['text'])
            self.assertTrue(staged['ready_for_human_review'])
            self.assertEqual(staged['final_files'],{'a.py':'\n','b.py':'\n'})
            self.assertTrue(staged['workspace_discarded'])
            self.assertTrue(staged['source_unchanged'])
            self.assertEqual((self.root/'a.py').read_text(),'A = 1\n')
            self.assertEqual(staged['candidate_execution'],'disabled')
            self.assertEqual(len(captured),1)

    def test_selected_source_is_opt_in_exact_and_does_not_change_authority(self):
        handle=self.function_handle({'filename':'a.py','start_line':2,'end_line':2})
        before=handle.report()
        legacy=build_region_request(handle,generation_profile='bounded-direct')
        self.assertEqual(legacy,build_region_request(handle,generation_profile='bounded-direct',include_selected_source=False))
        built=build_region_request(handle,generation_profile='bounded-direct',include_selected_source=True)
        context=json.loads(built['payload']['messages'][1]['content'])
        card=next(iter(context['selected_regions'].values()))
        self.assertEqual(card['selected_source_lines'],['    return value + offset'])
        self.assertEqual(card['start_line'],2)
        self.assertEqual(context['initial_file_lines']['a.py'][0],'def adjust(value, *, offset=0):')
        self.assertNotIn('b.py',{r['filename'] for r in context['selected_regions'].values()})
        self.assertEqual(built['payload']['format'],legacy['payload']['format'])
        self.assertEqual(built['payload']['options'],legacy['payload']['options'])
        self.assertEqual(built['prompt_version'],legacy['prompt_version']+'-selected-source-v1')
        self.assertIn('not a replacement template',built['payload']['messages'][0]['content'])
        self.assertEqual(handle.report(),before)
        self.assertFalse(built['authorization_granted'])
        self.assertEqual(built['model_requests'],0)

    def test_selected_source_preserves_whole_function_and_indentation(self):
        handle=self.function_handle()
        built=build_region_request(handle,generation_profile='bounded-direct',
            presentation='function-focused-v1',include_selected_source=True)
        card=next(iter(json.loads(built['payload']['messages'][1]['content'])['selected_regions'].values()))
        self.assertEqual(card['selected_source_lines'],['def adjust(value, *, offset=0):','    return value + offset'])
        self.assertEqual(card['kind'],'whole_module_function')
        self.assertIn('complete function declaration',card['replacement_requirement'])

    def test_selected_source_rejects_invalid_option_and_bounded_payload(self):
        handle=self.open()
        for value in (1,None,'yes',[]):
            with self.assertRaises(SafetyError):
                build_region_request(handle,generation_profile='bounded-direct',include_selected_source=value)
        with patch('region_request.MAX_RESPONSE_BYTES',1):
            with self.assertRaises(SafetyError):
                build_region_request(handle,generation_profile='bounded-direct',include_selected_source=True)
        self.assertFalse(handle.report()['consumed'])

    def test_empty_region_replacement_is_distinct_from_forbidden_file_deletion(self):
        req=self.request();req['authorized_files']['b.py']=['read'];req['required_changed_files']=['a.py']
        def opened():
            handle=review.open_region_review(req,[{'filename':'a.py','start_line':1,'end_line':1}])
            self.reports.append(handle.report_path)
            return handle
        handle=opened();built=build_region_request(handle,generation_profile='bounded-direct')
        system=built['payload']['messages'][0]['content']
        self.assertIn('new_lines=[] means empty replacement',system)
        self.assertIn('No execution, new files or file deletion.',system)
        self.assertNotIn('No execution, new files or deletion;',system)
        self.assertEqual(built['prompt_version'],'selected-regions-request-3')
        rid=next(iter(handle.preview()['regions']))
        result=handle.stage(json.dumps({'version':3,'changes':[{'operation':'replace_region','region_id':rid,'new_lines':[]}]}))
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['final_files']['a.py'],'\n')
        self.assertEqual((self.root/'a.py').read_text(),'A = 1\n')
        self.assertEqual(result['candidate_execution'],'disabled')
        self.assertTrue(result['workspace_discarded'])
        # A fresh explicit file-delete proposal remains unsupported; no silent conversion.
        handle=opened();rid=next(iter(handle.preview()['regions']))
        rejected=handle.stage(json.dumps({'version':3,'changes':[{'operation':'delete','region_id':rid,'new_lines':[]}]}))
        self.assertFalse(rejected['ready_for_human_review'])
        self.assertEqual(rejected['applied_temporary_paths'],[])
        self.assertTrue((self.root/'a.py').is_file())

    def test_coder_selection_is_explicit_and_only_model_changes(self):
        handle=self.open()
        default=build_region_request(handle,generation_profile='bounded-direct')
        coder=build_region_request(handle,generation_profile='bounded-direct',model='qwen2.5-coder:3b-instruct-q4_K_M')
        expected=json.loads(json.dumps(default['payload']))
        expected['model']='qwen2.5-coder:3b-instruct-q4_K_M'
        self.assertEqual(coder['payload'],expected)
        self.assertNotEqual(coder['payload_sha256'],default['payload_sha256'])
        for model in ('qwen2.5-coder:latest','qwen2.5-coder:7b-instruct-q4_K_M','other',None,[]):
            with self.assertRaises(SafetyError):
                build_region_request(handle,generation_profile='bounded-direct',model=model)
        handle.cancel()

    setUp = region_fixtures.OfflineAdapterTests.setUp
    tearDown = region_fixtures.OfflineAdapterTests.tearDown
    request = region_fixtures.OfflineAdapterTests.request
    open = region_fixtures.OfflineAdapterTests.open

    def function_handle(self, selection=None):
        from git_checkpoints import _git
        (self.root/'a.py').write_bytes(b'def adjust(value, *, offset=0):\n    return value + offset\n')
        _git(self.root,'add','a.py')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','-m','Prepare function presentation fixture')
        request=self.request();request['authorized_files']['b.py']=['read'];request['required_changed_files']=['a.py']
        handle=review.open_region_review(request,[selection or {'filename':'a.py','start_line':1,'end_line':2}])
        self.reports.append(handle.report_path)
        return handle

    def test_function_focus_is_explicit_legacy_payload_and_schema_unchanged(self):
        handle=self.function_handle();before=handle.report()
        legacy=build_region_request(handle,generation_profile='bounded-direct')
        self.assertEqual(legacy,build_region_request(handle,generation_profile='bounded-direct',presentation='legacy'))
        focused=build_region_request(handle,generation_profile='bounded-direct',presentation='function-focused-v1')
        a=json.loads(legacy['payload']['messages'][1]['content']);b=json.loads(focused['payload']['messages'][1]['content'])
        self.assertEqual(a['task'],b['task']);self.assertEqual(a['initial_file_lines'],b['initial_file_lines'])
        self.assertEqual(legacy['payload']['format'],focused['payload']['format'])
        self.assertEqual(legacy['payload']['options'],focused['payload']['options'])
        card=next(iter(b['selected_regions'].values()))
        self.assertEqual(card['kind'],'whole_module_function')
        self.assertEqual(card['declaration'],'def adjust(value, *, offset=0):')
        self.assertEqual(card['selected_source_lines'],['def adjust(value, *, offset=0):','    return value + offset'])
        self.assertIn('function-focused-v1',focused['prompt_version'])
        self.assertEqual(handle.report(),before);self.assertFalse(focused['authorization_granted'])

    def test_function_focus_rejects_body_only_and_non_function_selections(self):
        handle=self.function_handle({'filename':'a.py','start_line':2,'end_line':2})
        with self.assertRaisesRegex(SafetyError,'whole undecorated'):
            build_region_request(handle,generation_profile='bounded-direct',presentation='function-focused-v1')
        handle=self.open()
        with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct',presentation='function-focused-v1')
        self.assertFalse(handle.report()['consumed'])

    def test_unknown_presentation_cannot_silently_fall_back(self):
        handle=self.open()
        for value in (None,True,'auto','function-focused-v2'):
            with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct',presentation=value)

    def test_scope_example_is_explicit_versioned_and_leaves_legacy_payload_unchanged(self):
        handle=self.open()
        old=build_region_request(handle,generation_profile='bounded-direct')
        self.assertEqual(old,build_region_request(handle,generation_profile='bounded-direct',include_scope_example=False))
        new=build_region_request(handle,generation_profile='bounded-direct',include_scope_example=True)
        self.assertEqual(new['payload']['format'],old['payload']['format'])
        self.assertEqual(new['payload']['messages'][1],old['payload']['messages'][1])
        self.assertEqual(new['payload']['options'],old['payload']['options'])
        self.assertEqual(new['prompt_version'],old['prompt_version']+'-scope-example-1')
        self.assertNotEqual(new['payload_sha256'],old['payload_sha256'])
        self.assertIn('Do not indent it inside the preceding function',new['payload']['messages'][0]['content'])
        self.assertEqual(new['model_requests'],0)
        self.assertFalse(handle.report()['consumed'])
        for invalid in (None,1,'yes'):
            with self.assertRaises(SafetyError):
                build_region_request(handle,generation_profile='bounded-direct',include_scope_example=invalid)

    def test_example_function_and_module_stage_without_scope_or_scaffold_loss(self):
        from evaluations.contract_diagnostics import unittest_scaffolding_contract
        example=scope_example(); names={'a.py':'whole_function','b.py':'whole_test_module'}
        sources={n:'\n'.join(example[key]['before'])+'\n' for n,key in names.items()}
        for name,text in sources.items():(self.root/name).write_bytes(text.encode('utf-8'))
        from git_checkpoints import _git
        _git(self.root,'add','a.py','b.py')
        _git(self.root,'-c','user.name=Offline fixture','-c','user.email=fixture@example.invalid',
             'commit','--quiet','-m','Prepare trusted scope example baseline')
        handle=review.open_region_review(self.request(),[
            {'filename':n,'start_line':1,'end_line':len(example[key]['before'])} for n,key in names.items()])
        self.reports.append(handle.report_path)
        changes=[{'operation':'replace_region','region_id':rid,
                  'new_lines':example[names[region['filename']]]['replacement_lines']}
                 for rid,region in handle.preview()['regions'].items()]
        result=handle.stage(json.dumps({'version':3,'changes':changes}))
        self.assertTrue(result['ready_for_human_review'])
        self.assertEqual(result['budget_used'],2)
        self.assertTrue(result['source_unchanged']);self.assertTrue(result['workspace_discarded'])
        module=ast.parse(result['final_files']['a.py'])
        self.assertEqual(module.body[0].name,'adjust')
        self.assertTrue(unittest_scaffolding_contract(sources['b.py'],result['final_files']['b.py'],'b.py')['passed'])
        for name,text in sources.items():self.assertEqual((self.root/name).read_text(),text)

    def test_example_has_no_authority_and_mutations_do_not_change_future_examples(self):
        example=scope_example();example['whole_function']['replacement_lines'][0]='BROKEN'
        self.assertEqual(scope_example()['whole_function']['replacement_lines'][0],'def adjust(value):')
        # Reproduces the observed scope loss without repairing or executing it.
        broken='def preceding():\n    return 1\n'+ '\n'.join('    '+line for line in scope_example()['whole_function']['replacement_lines'])
        self.assertNotIn('adjust',[n.name for n in ast.parse(broken).body if isinstance(n,ast.FunctionDef)])

    def test_schema_contains_only_live_region_ids_and_strict_fields(self):
        handle = self.open(); built = build_region_request(handle,generation_profile='bounded-direct')
        item = built['payload']['format']['properties']['changes']['items']
        self.assertEqual(set(item['properties']), {'operation','region_id','new_lines'})
        self.assertFalse(item['additionalProperties'])
        self.assertEqual(item['properties']['region_id']['enum'], list(handle.preview()['regions']))
        self.assertEqual(built['payload']['format']['properties']['version']['const'],3)
        self.assertEqual(built['payload']['format']['properties']['changes']['maxItems'],2)

    def test_read_only_context_has_no_edit_id_and_host_paths_are_omitted(self):
        req = self.request();req['authorized_files']['b.py']=['read']
        handle = review.open_region_review(req,[{'filename':'a.py','start_line':1,'end_line':1}])
        self.reports.append(handle.report_path)
        built=build_region_request(handle,generation_profile='bounded-direct')
        context=json.loads(built['payload']['messages'][1]['content'])
        self.assertEqual(context['initial_file_lines']['b.py'],['B = 2',''])
        self.assertEqual({r['filename'] for r in context['selected_regions'].values()},{'a.py'})
        self.assertNotIn('initial_files',context)
        self.assertNotIn(str(self.root),json.dumps(built['payload']))
        self.assertNotIn(str(handle.report_path),json.dumps(built['payload']))

    def test_profiles_explicit_standard_unchanged_and_bounded_limits_retained(self):
        handle=self.open()
        with self.assertRaises(TypeError):build_region_request(handle)
        standard=build_region_request(handle,generation_profile='standard')
        bounded=build_region_request(handle,generation_profile='bounded-direct')
        self.assertNotIn('think',standard['payload'])
        self.assertEqual(standard['payload']['options'],{'temperature':0,'num_ctx':8192})
        self.assertFalse(bounded['payload']['think'])
        self.assertEqual(bounded['payload']['options']['num_predict'],4096)
        self.assertEqual(standard['payload']['messages'],bounded['payload']['messages'])
        for profile in (None,'fast',True):
            with self.assertRaises(SafetyError):build_region_request(handle,generation_profile=profile)

    def test_build_is_deterministic_data_only_and_does_not_consume(self):
        handle=self.open();before=handle.report()
        with (patch.object(review,'_observe',side_effect=AssertionError('No source reads')),
              patch('builtins.open',side_effect=AssertionError('No files'))):
            first=build_region_request(handle,generation_profile='bounded-direct')
            second=build_region_request(handle,generation_profile='bounded-direct')
        self.assertEqual(first,second)
        self.assertFalse(first['authorization_granted'])
        self.assertEqual(first['model_requests'],0)
        self.assertTrue(first['fresh_source_reverification_required_before_generation'])
        self.assertEqual(handle.report(),before)
        first['payload']['messages'].clear()
        self.assertTrue(build_region_request(handle,generation_profile='bounded-direct')['payload']['messages'])

    def test_saved_or_consumed_handles_cannot_prepare_requests(self):
        handle=self.open()
        with self.assertRaises(SafetyError):build_region_request(handle.report(),generation_profile='bounded-direct')
        handle.cancel()
        with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct')

    def test_tampered_context_and_bounded_payload_fail_closed(self):
        handle=self.open();handle._report['inspected_files']['a.py']='A = 999\n'
        with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct')
        handle=self.open()
        with patch('region_request.MAX_RESPONSE_BYTES',1):
            with self.assertRaises(SafetyError):build_region_request(handle,generation_profile='bounded-direct')
        self.assertFalse(handle.report()['consumed'])

    def test_old_region_ids_not_reused_across_handles(self):
        first=self.open();second=self.open()
        a=build_region_request(first,generation_profile='bounded-direct')
        b=build_region_request(second,generation_profile='bounded-direct')
        self.assertNotEqual(a['manifest_sha256'],b['manifest_sha256'])
        self.assertNotEqual(a['payload_sha256'],b['payload_sha256'])


if __name__=='__main__':unittest.main()
