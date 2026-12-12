"""AST fixture inspection only; no snippets or candidate functions execute."""
import copy
import ast
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from alfha.prototypes import storage_scope_prototype as prototype
from evaluations import functional_validation as active
from evaluations.functional_harness import make_request

ROOT=Path(__file__).resolve().parent.parent/'pilots/task_manager'


class StorageSyntaxPrototypeTests(unittest.TestCase):
    def source(self,body):return 'def complete_task(path, task_id):\n'+body

    def test_reference_acceptance_is_only_syntax(self):
        text='\n'.join(json.loads((ROOT/'review_example.json').read_text())['function_lines'])
        result=prototype.inspect_storage_syntax(text)
        self.assertTrue(result['accepted_syntax'])
        self.assertFalse(result['execution_authorized']);self.assertFalse(result['generation_authorized'])
        self.assertFalse(result['application_authorized'])
        self.assertEqual(result['runtime_security'],'not_verified')
        self.assertEqual(result['functional_correctness'],'not_verified')

    def test_review_corpus_and_untrusted_claimed_result(self):
        corpus=json.loads((ROOT/'storage_capability_review_cases.json').read_text())
        for case in corpus['cases']:
            with self.subTest(case=case['id']):
                checked=prototype.inspect_storage_syntax(case['source'])
                # A returned dictionary is data; future host grading must reject
                # its wrong type. This prototype never accepts a claimed pass.
                self.assertEqual(checked['accepted_syntax'],case['id']=='claimed_pass_result')
                self.assertEqual(checked['functional_correctness'],'not_verified')

    def test_reserved_bindings_in_loops_assignments_arguments_and_nested_defs(self):
        sources=[self.source(body) for body in (
            '    path = "outside"\n    return False\n',
            '    for path in []:\n        pass\n    return False\n',
            '    save_tasks = len\n    return False\n',
            '    len = load_tasks\n    return False\n',
            '    return [path for path in []]\n',
            '    def load_tasks():\n        pass\n    return False\n')]
        sources.append('def complete_task(load_tasks, task_id):\n    return False\n')
        for source in sources:self.assertFalse(prototype.inspect_storage_syntax(source)['accepted_syntax'])

    def test_helper_extraction_passing_and_indirect_calls(self):
        for body in ('    return list([load_tasks])\n','    return save_tasks(path, load_tasks)\n',
                     '    return (load_tasks if task_id else save_tasks)(path)\n',
                     '    return load_tasks.__globals__\n','    return task_id(path)\n'):
            self.assertFalse(prototype.inspect_storage_syntax(self.source(body))['accepted_syntax'])

    def test_exact_path_reference_arity_no_keywords_or_starred(self):
        for body in ('    return load_tasks("../outside")\n','    return load_tasks()\n',
                     '    return save_tasks(path)\n','    return load_tasks(path=path)\n',
                     '    return save_tasks(*[path, []])\n','    return load_tasks(str(path))\n'):
            self.assertFalse(prototype.inspect_storage_syntax(self.source(body))['accepted_syntax'])

    def test_contract_and_unsupported_constructs(self):
        for source in ('import os\ndef complete_task(path, task_id): return False\n',
                       'def complete_task(path, task_id=None): return False\n',
                       '@decorator\ndef complete_task(path, task_id): return False\n',
                       'async def complete_task(path, task_id): return False\n',
                       'def complete_task(path, task_id): return False\nraise Exception()\n',
                       self.source('    return __builtins__\n')):
            self.assertFalse(prototype.inspect_storage_syntax(source)['accepted_syntax'])

    def test_parse_size_node_and_type_limits(self):
        for source in (None,{},'def broken(', '\ud800'):
            self.assertFalse(prototype.inspect_storage_syntax(source)['accepted_syntax'])
        with patch.object(prototype,'MAX_BYTES',3):
            self.assertEqual(prototype.inspect_storage_syntax('pass')['diagnostics'][0]['code'],'source_size_limit')
        with patch.object(prototype,'MAX_NODES',1):
            self.assertEqual(prototype.inspect_storage_syntax('pass')['diagnostics'][0]['code'],'ast_node_limit')
        with patch.object(prototype,'MAX_NODES',2):
            self.assertEqual(prototype.inspect_storage_syntax('pass')['diagnostics'][0]['code'],'require_one_top_level_function')

    def test_no_io_execution_mutation_or_active_policy_change(self):
        before=(copy.deepcopy(active.PURE_CALLS),copy.deepcopy(active.ALLOWED_NODES))
        source=self.source('    return load_tasks(path)\n')
        original_compile=compile
        def ast_only(*args,**kwargs):
            flags=args[3] if len(args)>3 else kwargs.get('flags',0)
            self.assertTrue(flags & ast.PyCF_ONLY_AST)
            result=original_compile(*args,**kwargs)
            self.assertIsInstance(result,ast.AST)
            return result
        with (patch('builtins.open',side_effect=AssertionError('No file IO')),
              patch('builtins.compile',side_effect=ast_only)):
            self.assertTrue(prototype.inspect_storage_syntax(source)['accepted_syntax'])
        self.assertEqual((active.PURE_CALLS,active.ALLOWED_NODES),before)
        self.assertFalse(active.validate_source(source,{'function':'complete_task','parameters':['path','task_id']})['static_policy_passed'])
        with self.assertRaises(ValueError):make_request('task_manager_completion',source)


if __name__=='__main__':unittest.main()
