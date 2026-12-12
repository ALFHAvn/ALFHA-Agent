"""Exercise the offline scope, worker layout and host grader with trusted fixtures."""

import copy
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluations import coverage_utilization_profile as profile
from evaluations import coverage_utilization_worker as worker
from tests.test_docker_transport import FakeDocker
from tests.test_task_manager_profile import verification


class UtilizationProfileTests(unittest.TestCase):
    def setUp(self):
        self.sources = {
            'coverage_windows.py': 'def summarize_coverage(intervals):\n    return {}\n',
            'window_clip.py': 'def clip_windows(intervals, start, end):\n    return []\n',
            'window_metrics.py': 'def summarize_usage(summary, start, end):\n    return {}\n',
            'window_report.py': Path(profile.ACCEPTANCE).with_name('window_report.py').read_text(encoding='utf-8'),
        }
        self.pins = {name: hashlib.sha256(source.encode()).hexdigest()
                     for name, source in self.sources.items()}
        self.enterContext(patch.object(profile, 'SOURCE_HASHES', self.pins))
        self.job = profile.make_job(self.sources)
        self.fixed = profile.cases()

    def frames(self):
        request = self.job['request']
        frames = [{'kind': 'start', 'version': 1, 'request_id': request['request_id'],
                   'task_id': request['task_id']}]
        for index, case in enumerate(self.fixed):
            frames.extend([
                {'kind': 'vector_start', 'index': index},
                {'kind': 'vector_result', 'index': index, 'status': 'returned',
                 'value': copy.deepcopy(profile.expected_observation(case)),
                 'args_after': copy.deepcopy(case['args']), 'new_list': False, 'error': None},
            ])
        return frames + [{'kind': 'end', 'count': len(self.fixed)}]

    def grade(self, frames, *, cleanup=True):
        evidence = verification()
        doc = FakeDocker().doc
        raw = {'status': 'completed', 'exit_status': 0, 'timed_out': False,
               'output_truncated': False, 'io_incomplete': False, 'stderr': '',
               'stdout': ''.join(json.dumps(frame) + '\n' for frame in frames),
               'identity': evidence['identity'], 'inspection': doc, 'container_state': doc['State'],
               'policy_verification': [],
               'cleanup': {'status': 'removed', 'verified_absent': cleanup, 'evidence': {'mock': True}}}
        return profile.grade(self.job, raw, evidence, evidence)

    def test_only_fixed_args_reach_unexecuted_worker(self):
        self.assertEqual(len(self.fixed), 9)
        self.assertEqual(self.job['request']['vectors'], [{'args': case['args']} for case in self.fixed])
        self.assertNotIn('precision_feedback_counterexample', self.job['program'])
        compile(self.job['program'], '<unexecuted worker>', 'exec')
        profile.validate_job(self.job)
        self.assertFalse(self.job['execution_authorized'])
        self.assertFalse(profile.EXECUTION_ENABLED)
        with patch('subprocess.Popen', side_effect=AssertionError('Execution forbidden')):
            self.assertEqual(profile.execute(self.job, approved=True)['status'], 'blocked')

    def test_rejects_altered_read_only_source_and_missing_or_extra_files(self):
        for value in ({**self.sources, 'window_report.py': self.sources['window_report.py'] + '\n'},
                      {**self.sources, 'extra.py': ''},
                      {name: text for name, text in self.sources.items() if name != 'window_clip.py'}):
            with self.subTest(names=list(value)), self.assertRaises(ValueError):
                profile.make_job(value)
        with patch.object(profile, 'ACCEPTANCE_HASH', '0' * 64), self.assertRaisesRegex(ValueError, 'manifest'):
            profile.validate_job(self.job)

    def test_forged_authority_or_changed_worker_inputs_fail_closed(self):
        truncated = {**self.job['request'], 'vectors': self.job['request']['vectors'][:-1]}
        for changes in ({'request': truncated}, {'execution_authorized': True},
                        {'program': self.job['program'] + '\n'}, {'image': 'python:latest'}):
            with self.subTest(keys=list(changes)), self.assertRaises(ValueError):
                profile.validate_job({**self.job, **changes})

    def test_existing_candidate_policy_and_pipeline_import_boundary(self):
        source = "def clip_windows(intervals, start, end):\n    return open('file')\n"
        self.pins['window_clip.py'] = hashlib.sha256(source.encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, 'policy rejected'):
            profile.make_job({**self.sources, 'window_clip.py': source})
        pipeline = self.sources['window_report.py'].replace('from window_clip', 'from os')
        with self.assertRaisesRegex(ValueError, 'pipeline boundary'):
            worker._pipeline_body(pipeline)

    def test_clipping_identity_observer_rejects_reused_input_and_repeated_pairs(self):
        original = [[0, 4]]
        retained = profile.input_containers([original])
        pair = [0, 4]
        self.assertTrue(worker._fresh_windows([[0, 4]], retained))
        for windows in (original, [original[0]], [pair, pair], [(0, 4)]):
            with self.subTest(windows=windows):
                self.assertFalse(worker._fresh_windows(windows, retained))

    def test_trusted_pipeline_captures_observations_at_function_boundaries(self):
        pipeline = compile(worker._pipeline_body(self.sources['window_report.py']), '<trusted fixture>', 'exec')
        args = [[[-1, 2]], 0, 3]

        def clip(intervals, start, end):
            self.assertEqual([intervals, start, end], args)
            return [[0, 2]]

        def merge(clipped):
            self.assertEqual(clipped, [[0, 2]])
            return {'windows': [[0, 2]], 'total_duration': 2}

        def mutate_summary(summary, start, end):
            self.assertEqual((start, end), (0, 3))
            summary['windows'][0][1] = 3
            return summary

        loaded = {'clip_windows': clip, 'summarize_coverage': merge, 'summarize_usage': mutate_summary}
        with patch.object(worker, '_plain', copy.deepcopy, create=True), patch.object(
            worker, 'input_containers', profile.input_containers, create=True,
        ):
            result = worker._pipeline_observation(args, loaded, pipeline)
        self.assertEqual(result['clipped'], [[0, 2]])
        self.assertTrue(result['clipped_fresh'])
        self.assertFalse(result['metrics_fresh'])
        self.assertEqual(result['summary_before']['windows'], [[0, 2]])
        self.assertEqual(result['summary_after']['windows'], [[0, 3]])

    def test_grades_original_and_supplemental_cases_separately(self):
        result = self.grade(self.frames())
        self.assertEqual((result['original_cases_passed'], result['supplemental_passed']), (8, True))
        frames = self.frames()
        frames[-2]['value']['report']['metrics']['utilization_basis_points'] = 10000
        result = self.grade(frames)
        self.assertEqual((result['original_cases_passed'], result['supplemental_passed']), (8, False))
        self.assertEqual(result['failure_domain'], 'functional_assertion')

    def test_rejects_inaccurate_clip_mutation_alias_and_missing_observations(self):
        for field, payload in (
            ('clipped', [[0, 1]]), ('clipped_fresh', False), ('metrics_fresh', False),
            ('summary_after', {'windows': [], 'total_duration': 9}),
        ):
            frames = self.frames()
            frames[2]['value'][field] = payload
            with self.subTest(field=field):
                self.assertFalse(self.grade(frames)['results'][0]['passed'])
        frames = self.frames()
        frames[2]['value']['metrics_fresh'] = 1
        self.assertEqual(self.grade(frames)['status'], 'malformed_result')
        frames = self.frames()
        frames[8]['args_after'][0][0][1] += 1
        self.assertFalse(self.grade(frames)['results'][3]['arguments_unchanged'])
        self.assertEqual(self.grade(self.frames(), cleanup=False)['failure_domain'], 'runtime_verification')
