"""Exact source as inert text and synthetic worker frames only."""
import ast
import copy
import json
import unittest
from unittest.mock import patch

from evaluations import restock_pack_size_profile as profile
from evaluations import restock_profile as delivered
from tests.test_restock_profile import source_text as delivered_source
from tests.test_docker_transport import FakeDocker
from tests.test_task_manager_profile import verification


def source_text():
    return delivered_source().replace(
        "        shortage = max(item['target'] - item['stock'], 0)\n",
        "        deficit = max(item['target'] - item['stock'], 0)\n"
        "        pack_size = item.get('pack_size', 1)\n"
        "        if deficit > 0:\n"
        "            purchased_quantity = (deficit + pack_size - 1) // pack_size * pack_size\n"
        "            shortage = purchased_quantity\n"
        "        else:\n"
        "            shortage = 0\n",
        1,
    )


class RestockPackSizeProfileTests(unittest.TestCase):
    def setUp(self):
        self.source = source_text()
        self.job = profile.make_job({'restock.py': self.source})
        self.vectors = profile.vectors()
        self.evidence = verification()

    def frames(self):
        request = self.job['request']
        frames = [{'kind': 'start', 'version': 1, 'request_id': request['request_id'],
                   'task_id': profile.TASK_ID}]
        for index, vector in enumerate(self.vectors):
            frames.extend([
                {'kind': 'vector_start', 'index': index},
                {'kind': 'vector_result', 'index': index, 'status': 'returned',
                 'value': {'result': copy.deepcopy(vector['expected']), 'fresh': True},
                 'args_after': copy.deepcopy(vector['args']), 'new_list': False, 'error': None},
            ])
        return frames + [{'kind': 'end', 'count': len(self.vectors)}]

    def grade(self, frames, *, cleanup_verified=True):
        doc = FakeDocker().doc
        raw = {'status': 'completed', 'exit_status': 0, 'timed_out': False,
               'output_truncated': False, 'io_incomplete': False,
               'stdout': ''.join(json.dumps(frame) + '\n' for frame in frames), 'stderr': '',
               'identity': self.evidence['identity'], 'inspection': doc, 'container_state': doc['State'],
               'policy_verification': [], 'cleanup': {'status': 'removed',
                   'verified_absent': cleanup_verified, 'evidence': {'mock': True}}}
        return profile.grade(self.job, raw, self.evidence, self.evidence)

    def test_exact_offline_job_and_compatibility_cases(self):
        self.assertEqual(len(self.vectors), 14)
        self.assertEqual(self.vectors[:8], delivered.vectors())
        profile.validate_job(self.job)
        self.assertFalse(profile.EXECUTION_ENABLED)
        self.assertFalse(self.job['execution_authorized'])
        self.assertTrue(all(set(v) == {'args'} for v in self.job['request']['vectors']))
        program = self.job['program']
        compile(ast.parse(program), '<unexecuted-worker>', 'exec')
        self.assertIn('value=_plain(observe_restock(value, _restock_inputs))', program)
        self.assertNotIn("'expected':", program)
        with patch('subprocess.Popen', side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job, approved=True)['status'], 'blocked')

    def test_hash_scope_and_policy_mismatches_fail_closed(self):
        for files in ({'restock.py': delivered_source()}, {'restock.py': self.source + '\n'},
                      {'../restock.py': self.source}, {'restock.py': self.source, 'README.md': ''}):
            with self.subTest(files=list(files)), self.assertRaises(ValueError):
                profile.make_job(files)
        with self.assertRaises(ValueError):
            delivered.validate_job(self.job)
        with patch.object(profile, 'ACCEPTANCE_HASH', '0' * 64), self.assertRaises(ValueError):
            profile.make_job({'restock.py': self.source})
        with patch.object(profile.harness.policy, 'validate_source', return_value={
                'static_policy_passed': False, 'diagnostics': ['denied']}), self.assertRaisesRegex(ValueError, 'policy rejected'):
            profile.validate_job(self.job)

    def test_job_rejects_missing_vectors_and_forged_authority(self):
        for key in ('program_sha256', 'source_sha256', 'acceptance_sha256', 'profile_sha256'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                profile.validate_job({**self.job, key: '0' * 64})
        request = {**self.job['request'], 'vectors': self.job['request']['vectors'][:8]}
        with self.assertRaises(ValueError):
            profile.validate_job({**self.job, 'request': request})
        with self.assertRaises(ValueError):
            profile.validate_job({**self.job, 'execution_authorized': True})

    def test_host_grades_exact_types_and_unchanged_nested_inputs(self):
        result = self.grade(self.frames())
        self.assertTrue(result['passed'])
        self.assertEqual(result['passed_count'], 14)
        frames = self.frames()
        frames[-2]['value']['result']['total_units'] = float(9007199254740994)
        self.assertFalse(self.grade(frames)['passed'])
        frames = self.frames()
        frames[2 + 2 * 12]['args_after'][0][0]['metadata']['supplier'].append('mutated')
        self.assertFalse(self.grade(frames)['passed'])

    def test_missing_or_false_freshness_and_unverified_cleanup_fail(self):
        for freshness in ({}, {'fresh': False}, {'fresh': 1}):
            frames = self.frames()
            frames[2]['value'] = {'result': frames[2]['value']['result'], **freshness}
            with self.subTest(freshness=freshness):
                self.assertFalse(self.grade(frames)['passed'])
        self.assertFalse(self.grade(self.frames(), cleanup_verified=False)['passed'])
