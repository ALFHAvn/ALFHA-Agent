"""Check binding and grading with trusted objects and synthetic transport frames."""

import copy
import hashlib
import json
import unittest
from unittest.mock import patch

from evaluations import coverage_summary_profile as profile
from tests.test_docker_transport import FakeDocker
from tests.test_task_manager_profile import verification


class CoverageSummaryProfileTests(unittest.TestCase):
    def setUp(self):
        # Candidate text is only parsed and assembled. This fixture is never invoked.
        self.source = "def summarize_coverage(intervals):\n    return {'windows': [], 'total_duration': 0}\n"
        digest = hashlib.sha256(self.source.encode()).hexdigest()
        self.enterContext(patch.object(profile, 'SOURCE_HASH', digest))
        self.job = profile.make_job({profile.FILENAME: self.source})
        self.fixed = profile.vectors()
        self.evidence = verification()

    def frames(self):
        request = self.job['request']
        frames = [{'kind': 'start', 'version': 1, 'request_id': request['request_id'],
                   'task_id': request['task_id']}]
        for index, case in enumerate(self.fixed):
            frames.extend([
                {'kind': 'vector_start', 'index': index},
                {'kind': 'vector_result', 'index': index, 'status': 'returned',
                 'value': {'result': copy.deepcopy(case['expected']), 'fresh': True},
                 'args_after': copy.deepcopy(case['args']), 'new_list': False, 'error': None},
            ])
        return frames + [{'kind': 'end', 'count': len(self.fixed)}]

    def grade(self, frames, *, cleanup=True):
        doc = FakeDocker().doc
        raw = {'status': 'completed', 'exit_status': 0, 'timed_out': False,
               'output_truncated': False, 'io_incomplete': False,
               'stdout': ''.join(json.dumps(frame) + '\n' for frame in frames), 'stderr': '',
               'identity': self.evidence['identity'], 'inspection': doc, 'container_state': doc['State'],
               'policy_verification': [], 'cleanup': {'status': 'removed', 'verified_absent': cleanup,
                                                     'evidence': {'mock': True}}}
        return profile.grade(self.job, raw, self.evidence, self.evidence)

    def test_job_is_data_and_carries_only_inputs(self):
        profile.validate_job(self.job)
        self.assertEqual(len(self.fixed), 8)
        self.assertEqual(self.job['request']['vectors'], [{'args': row['args']} for row in self.fixed])
        compile(self.job['program'], '<unexecuted worker>', 'exec')
        self.assertFalse(profile.EXECUTION_ENABLED)
        self.assertFalse(self.job['execution_authorized'])
        with patch('subprocess.Popen', side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job, approved=True)['status'], 'blocked')

    def test_wrong_candidate_or_scope_fails_closed(self):
        for files in ({profile.FILENAME: self.source + '\n'},
                      {profile.FILENAME: self.source, 'README.md': ''},
                      {'../coverage_windows.py': self.source}):
            with self.subTest(files=list(files)), self.assertRaises(ValueError):
                profile.make_job(files)
        with patch.object(profile, 'ACCEPTANCE_HASH', '0' * 64), self.assertRaisesRegex(ValueError, 'manifest'):
            profile.validate_job(self.job)

    def test_wrong_program_vectors_and_forged_authority_fail_closed(self):
        request = self.job['request']
        for changes in ({'program': self.job['program'] + '\n'},
                        {'profile_sha256': '0' * 64},
                        {'execution_authorized': True},
                        {'request': {**request, 'vectors': request['vectors'][:-1]}},
                        {'request': {**request, 'version': True}}):
            with self.subTest(keys=list(changes)), self.assertRaises(ValueError):
                profile.validate_job({**self.job, **changes})

    def test_static_policy_still_rejects_even_when_hash_matches(self):
        forbidden = "def summarize_coverage(intervals):\n    return open('data')\n"
        with patch.object(profile, 'SOURCE_HASH', hashlib.sha256(forbidden.encode()).hexdigest()):
            with self.assertRaisesRegex(ValueError, 'policy rejected'):
                profile.make_job({profile.FILENAME: forbidden})

    def test_trusted_observer_checks_outer_inner_and_repeated_aliases(self):
        inputs = [[2, 5]]
        retained = profile.input_containers([inputs])
        item = [2, 5]
        for windows, expected in (([[2, 5]], True), (inputs, False),
                                  ([inputs[0]], False), ([item, item], False)):
            value = {'windows': windows, 'total_duration': 3}
            with self.subTest(expected=expected):
                self.assertIs(profile._observe_coverage(value, retained)['fresh'], expected)

    def test_grades_fixed_values_exact_types_and_input_preservation(self):
        result = self.grade(self.frames())
        self.assertTrue(result['passed'])
        self.assertEqual(result['passed_count'], 8)
        self.assertEqual([row['case_id'] for row in result['results']], [case['id'] for case in self.fixed])
        frames = self.frames()
        frames[-2]['value']['result']['total_duration'] = 4.0
        self.assertFalse(self.grade(frames)['results'][-1]['value_matches'])
        frames = self.frames()
        frames[4]['args_after'][0][0][1] = 6
        self.assertFalse(self.grade(frames)['results'][1]['arguments_unchanged'])

    def test_no_freshness_or_cleanup_evidence_never_passes(self):
        frames = self.frames()
        self.assertEqual(self.grade(frames, cleanup=False)['failure_domain'], 'runtime_verification')
        frames[2]['value']['fresh'] = False
        result = self.grade(frames)
        self.assertEqual(result['failure_domain'], 'functional_assertion')
        self.assertFalse(result['results'][0]['result_identity_valid'])
        frames[2]['value']['fresh'] = 1
        self.assertEqual(self.grade(frames)['status'], 'malformed_result')
        del frames[2]['value']['fresh']
        self.assertEqual(self.grade(frames)['status'], 'malformed_result')

    def test_worker_runtime_failure_is_not_a_functional_assertion(self):
        frames = self.frames()
        frames[2].update(status='runtime_error', value=None, args_after=None, error='TypeError')
        result = self.grade(frames)
        self.assertEqual(result['failure_domain'], 'runtime')
        self.assertEqual(result['results'][0]['case_id'], 'empty')
        self.assertFalse(result['passed'])
