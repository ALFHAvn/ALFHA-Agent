"""Host-only binding/protocol tests. No candidate or worker execution."""
import ast
import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluations import task_summary_profile as profile
from evaluations import functional_harness as harness
from tests.test_functional_worker import raw_output


class SummaryProfileTests(unittest.TestCase):
    def setUp(self):
        # Trusted source fixture is data, deliberately never imported or called.
        self.module = ('"""Task Manager summary helper; no storage reads or writes."""\n\n'
                       'SUMMARY_VERSION = 1\n\n\n'
                       'def summarize_tasks(tasks):\n'
                       '    total = 0\n    pending = 0\n    completed = 0\n'
                       '    for task in tasks:\n'
                       "        if task.get('completed', False):\n"
                       '            completed += 1\n        else:\n            pending += 1\n'
                       "    return {'total': len(tasks), 'pending': pending, 'completed': completed}\n")
        self.request = profile.make_request({'summary.py': self.module})

    def frames(self):
        frames = [{'kind': 'start', 'version': 1, 'request_id': self.request['request_id'],
                   'task_id': profile.TASK_ID}]
        for i, vector in enumerate(profile.vectors()):
            frames.extend([{'kind': 'vector_start', 'index': i},
                           {'kind': 'vector_result', 'index': i, 'status': 'returned',
                            'calls': [{'value': copy.deepcopy(vector['expected']),
                                       'args_after': [copy.deepcopy(vector['tasks'])]} for _ in range(2)],
                            'new_dict': True, 'error': None}])
        frames.append({'kind': 'end', 'count': 8})
        return frames

    def grade(self, frames=None, **metadata):
        return profile._grade_observations(self.request, {**raw_output(frames or self.frames()), **metadata})

    def test_exact_binding_and_input_only_request(self):
        self.assertEqual(hashlib.sha256(self.module.encode()).hexdigest(), profile.MODULE_HASH)
        self.assertEqual(len(self.request['vectors']), 8)
        self.assertTrue(all(set(v) == {'args'} for v in self.request['vectors']))
        self.assertFalse(profile.EXECUTION_ENABLED)
        self.assertFalse(hasattr(profile, 'run'))

    def test_file_scope_and_module_hash(self):
        for files in ({}, {'summary.py': self.module, 'main.py': ''},
                      {'../summary.py': self.module}, {'summary.py': self.module + '\n'},
                      {'summary.py': self.module.encode()}):
            with self.subTest(files=list(files)), self.assertRaises(ValueError):
                profile.make_request(files)

    def test_function_hash_mismatch(self):
        with patch.object(profile, 'FUNCTION_HASH', '0' * 64), self.assertRaises(ValueError):
            profile.make_request({'summary.py': self.module})

    def test_manifest_hash_mismatch(self):
        with patch.object(profile, 'ACCEPTANCE_HASH', '0' * 64), self.assertRaises(ValueError):
            profile.make_request({'summary.py': self.module})

    def test_policy_rejection(self):
        with patch.object(harness.policy, 'validate_source', return_value={
                'static_policy_passed': False, 'diagnostics': ['blocked']}), self.assertRaisesRegex(ValueError, 'policy rejected'):
            profile.make_request({'summary.py': self.module})

    def test_incomplete_or_changed_requests(self):
        for key, value in (('source', 'def other(): pass'), ('function', 'other'),
                           ('parameters', []), ('vectors', []), ('version', True),
                           ('request_id', 'wrong'), ('task_id', 'other')):
            request = {**self.request, key: value}
            with self.subTest(key=key), self.assertRaises(ValueError):
                profile.worker_program(request)
        with self.assertRaises(ValueError):
            profile.worker_program({k: v for k, v in self.request.items() if k != 'source'})

    def test_program_is_only_text_no_expected_outcomes(self):
        text = profile.worker_program(self.request)
        ast.parse(text)  # Never compile/exec the candidate or generated worker here.
        self.assertIn('references[0] is not references[1]', text)
        self.assertIn('Restricted Docker worker required', text)
        self.assertNotIn("'expected':", text)
        self.assertNotIn('summary_acceptance.json', text)
        self.assertEqual(len(profile.profile_hash()), 64)

    def test_generic_task_registry_stays_closed(self):
        with self.assertRaises(ValueError):
            harness.make_request(profile.TASK_ID, self.request['source'])

    def test_program_is_stable_across_fresh_process_hash_seeds(self):
        request = {**self.request, 'request_id': '0' * 32}
        script = ('import json,hashlib; from evaluations import task_summary_profile as p; '
                  'r=json.loads(' + repr(json.dumps(request)) + '); '
                  'print(hashlib.sha256(p.worker_program(r).encode()).hexdigest())')
        outputs = [subprocess.check_output([sys.executable, '-B', '-c', script],
                   env={**os.environ, 'PYTHONHASHSEED': seed}, text=True,
                   cwd=Path(__file__).resolve().parent.parent, timeout=20).strip() for seed in ('1', '23')]
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0], hashlib.sha256(profile.worker_program(request).encode()).hexdigest())

    def test_jobs_are_bound_disabled_and_require_runtime_evidence(self):
        job = profile.make_job({'summary.py': self.module})
        profile.validate_job(job)
        self.assertFalse(profile.execute(job)['candidate_executed'])
        self.assertFalse(profile.grade(job, raw_output(self.frames()), {}, {})['passed'])
        for key, value in (('program', 'changed'), ('profile_sha256', '0' * 64),
                           ('module_sha256', '0' * 64), ('execution_authorized', True),
                           ('image', 'python:latest')):
            with self.subTest(key=key), self.assertRaises(ValueError):
                profile.validate_job({**job, key: value})
        with patch.object(profile.cli_profile, '_transport_evidence') as evidence:
            result = profile.grade(job, raw_output(self.frames()), {}, {})
            # Request identity is different: even mocked runtime evidence cannot bypass it.
            self.assertFalse(result['passed'])
            evidence.assert_called_once()

    def test_public_grader_uses_verified_runtime_and_exact_request(self):
        job = profile.make_job({'summary.py': self.module})
        self.request = job['request']
        with patch.object(profile.cli_profile, '_transport_evidence') as evidence:
            self.assertTrue(profile.grade(job, raw_output(self.frames()), {}, {})['passed'])
            evidence.assert_called_once()

    def test_synthetic_correct_observations(self):
        result = self.grade()
        self.assertTrue(result['passed'])
        self.assertEqual(result['passed_count'], 8)

    def test_both_calls_and_fresh_identity_required(self):
        for mutate in ('identity', 'second_value', 'second_input', 'bool', 'extra_key'):
            frames = self.frames()
            row = frames[2]
            if mutate == 'identity': row['new_dict'] = False
            if mutate == 'second_value': row['calls'][1]['value']['total'] = 100
            if mutate == 'second_input': row['calls'][1]['args_after'] = [[{'changed': True}]]
            if mutate == 'bool': row['calls'][0]['value']['total'] = False
            if mutate == 'extra_key': row['calls'][0]['value']['other'] = 0
            with self.subTest(mutate=mutate):
                result = self.grade(frames)
                self.assertFalse(result['passed'])
                self.assertEqual(result['passed_count'], 7)

    def test_missing_forged_or_partial_observations(self):
        for mutate in ('missing_identity', 'missing_call', 'extra_field', 'forged_pass', 'identity_int'):
            frames = self.frames(); row = frames[2]
            if mutate == 'missing_identity': del row['new_dict']
            if mutate == 'missing_call': row['calls'].pop()
            if mutate == 'extra_field': row['calls'][0]['passed'] = True
            if mutate == 'forged_pass': row['passed'] = True
            if mutate == 'identity_int': row['new_dict'] = 1
            with self.subTest(mutate=mutate):
                self.assertEqual(self.grade(frames)['status'], 'malformed_result')

    def test_transport_cleanup_timeout_and_output_fail_closed(self):
        for metadata in ({'cleanup': {'verified_absent': False}}, {'timed_out': True},
                         {'exit_status': 1}, {'stderr': 'unexpected'}, {'output_truncated': True},
                         {'io_incomplete': True}, {'stdout': 'not json\n'}):
            with self.subTest(metadata=metadata):
                self.assertFalse(self.grade(**metadata)['passed'])

    def test_runtime_error_no_second_call_required(self):
        for calls in ([], [{'value': {'total': 0, 'pending': 0, 'completed': 0}, 'args_after': [[]]}]):
            frames = self.frames()
            frames[2].update(status='runtime_error', calls=calls, new_dict=False, error='RuntimeError: test')
            result = self.grade(frames)
            self.assertFalse(result['passed'])
            self.assertEqual(result['status'], 'runtime_error')

    def test_order_and_request_identity_fail_closed(self):
        frames = self.frames(); frames[0]['request_id'] = '0' * 32
        self.assertFalse(self.grade(frames)['passed'])
        frames = self.frames(); frames[2]['index'] = 7
        self.assertFalse(self.grade(frames)['passed'])


if __name__ == '__main__':
    unittest.main()
