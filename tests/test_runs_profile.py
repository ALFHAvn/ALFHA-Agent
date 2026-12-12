"""Exact source strings and synthetic observations only; no candidate execution."""
import ast
import copy
import hashlib
import json
import unittest
from unittest.mock import patch
from evaluations import runs_profile as profile
from tests.test_docker_transport import FakeDocker
from tests.test_task_manager_profile import verification

# Exact reviewed candidate as data. Never import/exec/call it in tests.
MODULE = '''"""Small sequence utility; review-only coding fixture."""
FORMAT_VERSION = 1

def encode_runs(values):
    """Return consecutive [value, count] pairs without changing values."""
    if not values:
        return []
    result = []
    current_value = values[0]
    count = 1
    for value in values[1:]:
        if value == current_value:
            count += 1
        else:
            result.append([current_value, count])
            current_value = value
            count = 1
    result.append([current_value, count])
    return result
'''


def frame(job):
    request = job['request']
    rows = []
    for index, vector in enumerate(profile.cases()):
        rows.append({'index': index, 'status': 'returned', 'calls_attempted': 2, 'error': None,
            'first_before': copy.deepcopy(vector['expected']), 'first_after': copy.deepcopy(vector['expected']),
            'second': copy.deepcopy(vector['expected']), 'args_after_first': copy.deepcopy(vector['args']),
            'args_after_second': copy.deepcopy(vector['args']), 'types_ok': True, 'outer_fresh': True,
            'pairs_unique': True, 'pairs_disjoint': True})
    return {'version': 1, **{key: request[key] for key in ('profile', 'request_id', 'module_sha256', 'source_sha256')}, 'rows': rows}


def raw(job):
    inspection = FakeDocker().doc
    return {'status': 'completed', 'exit_status': 0, 'timed_out': False, 'output_truncated': False,
            'io_incomplete': False, 'stderr': '', 'stdout': json.dumps(frame(job))+'\n', 'policy_verification': [],
            'identity': verification()['identity'], 'inspection': inspection, 'container_state': inspection['State'],
            'cleanup': {'status': 'removed', 'verified_absent': True, 'evidence': {'mock': True}}}


class RunsProfileTests(unittest.TestCase):
    def test_actual_identity_checks_detect_aliases_without_invoking_functions(self):
        self.assertTrue(all(profile.identity_observations([[1,2]], [[1,2]], [1,1]).values()))
        self.assertTrue(all(profile.identity_observations([], [], []).values()))
        shared=[1,2]
        self.assertFalse(profile.identity_observations([shared], [shared], [])['pairs_disjoint'])
        self.assertFalse(profile.identity_observations([shared,shared], [[1,2]], [])['pairs_unique'])
        result=[shared]
        self.assertFalse(profile.identity_observations(result, result, [])['outer_fresh'])
        self.assertFalse(profile.identity_observations(result, [[1,2]], result)['outer_fresh'])

    def test_actual_shape_checks_reject_nonlists_booleans_and_invalid_counts(self):
        for first in (None, ((1,2),), [(1,2)], [[1]], [[1,True]], [[1,0]], [[1,-1]], [[1,1.0]], [[True,1]]):
            self.assertFalse(profile.identity_observations(first, [], [])['types_ok'])

    def setUp(self):
        self.job = profile.build_job({'runs.py': MODULE})
        self.v = verification()

    def grade(self, mutate=None, *, job=None, output=None, after=None):
        result = output or raw(self.job)
        if mutate:
            document = json.loads(result['stdout']); mutate(document); result['stdout'] = json.dumps(document)
        return profile.grade(job or self.job, result, self.v, after or self.v)

    def test_exact_binding_and_six_vector_twelve_call_mock_grade(self):
        self.assertEqual(hashlib.sha256(MODULE.encode()).hexdigest(), profile.MODULE_SHA256)
        self.assertEqual(len(profile.validate_job(self.job)), 6)
        result = self.grade()
        self.assertTrue(result['passed'], result)
        self.assertEqual(result['passed_vectors'], 6)
        self.assertEqual(result['calls_observed'], 12)
        self.assertFalse(self.job['execution_authorized'])
        with patch('subprocess.Popen', side_effect=AssertionError('No native execution')):
            self.assertEqual(profile.execute(self.job)['status'], 'blocked')
            self.assertFalse(profile.execute(self.job)['candidate_executed'])

    def test_unknown_missing_changed_and_extra_source_rejected(self):
        for files in ({}, {'runs.py': MODULE+'\n'}, {'../runs.py': MODULE},
                      {'runs.py': MODULE, 'main.py': ''}, {'runs.py': None}):
            with self.assertRaises(ValueError): profile.build_job(files)
        with patch.object(profile.policy, 'validate_source', return_value={'static_policy_passed': False}):
            with self.assertRaises(ValueError): profile.build_job({'runs.py': MODULE})
        with patch.object(profile, 'CASE_SHA256', '0'*64):
            with self.assertRaises(ValueError): profile.build_job({'runs.py': MODULE})

    def test_existing_module_policy_and_general_worker_remain_unchanged(self):
        self.assertFalse(profile.policy.validate_source(MODULE,
            {'function':'encode_runs','parameters':['values']})['static_policy_passed'])
        with self.assertRaises(ValueError): profile.harness.make_request('encode_runs', self.job['request']['source'])

    def test_only_exact_function_and_inputs_enter_worker_not_expected_answers(self):
        self.assertEqual(self.job['module_source'], MODULE)
        self.assertEqual(hashlib.sha256(self.job['request']['source'].encode()).hexdigest(), profile.FUNCTION_SHA256)
        self.assertNotIn('FORMAT_VERSION', self.job['program'])
        self.assertNotIn('expected', self.job['request'])
        self.assertTrue(all(set(row)=={'args'} for row in self.job['request']['vectors']))
        ast.parse(self.job['program'])  # Never compile/execute the candidate program.
        observer = profile.WORKER.read_text()
        self.assertIn("sys.platform != 'linux'", observer)
        self.assertIn('os.getuid() != 65534', observer)
        self.assertIn('first = function(*args)', observer)
        self.assertIn('second = function(*args)', observer)
        self.assertLess(observer.index("row['first_before'] = _plain(first)"), observer.index('second = function(*args)'))

    def test_frozen_program_rebuild_uses_stable_set_order(self):
        before = profile._program(self.job['request'])
        with patch.object(profile.policy, 'PURE_CALLS', list(reversed(sorted(profile.policy.PURE_CALLS)))):
            self.assertEqual(before, profile._program(self.job['request']))

    def test_changed_program_profile_vectors_hash_and_authorization_fail_closed(self):
        for key, value in (('source', self.job['request']['source']+'\n'), ('source_sha256', '0'*64),
                           ('module_sha256', '0'*64), ('profile', 'other'), ('version', True),
                           ('request_id', 'bad'), ('vectors', [{'args': [[99]]}])):
            job=copy.deepcopy(self.job);job['request'][key]=value
            self.assertEqual(self.grade(job=job)['failure_domain'], 'job_policy')
        for key,value in (('module_source', MODULE+'\n'),('profile_sha256','bad'),('image','python:latest'),('execution_authorized',True)):
            job=copy.deepcopy(self.job);job[key]=value
            self.assertEqual(self.grade(job=job)['failure_domain'], 'job_policy')
        job=copy.deepcopy(self.job);job['program']+='\nprint("spoof")'
        job['program_sha256']=hashlib.sha256(job['program'].encode()).hexdigest()
        self.assertEqual(self.grade(job=job)['failure_domain'], 'job_policy')
        for key in self.job:
            job=copy.deepcopy(self.job);del job[key]
            self.assertEqual(self.grade(job=job)['failure_domain'], 'job_policy')

    def test_wrong_values_mutation_reuse_and_first_result_changes_fail(self):
        for key,value in (('first_before', []), ('first_after', []), ('second', []),
                           ('args_after_first', [[99]]), ('args_after_second', [[99]]),
                           ('types_ok', False), ('outer_fresh', False), ('pairs_unique', False), ('pairs_disjoint', False)):
            result=self.grade(lambda doc:doc['rows'][2].update({key:value}))
            self.assertFalse(result['passed'], key)
            self.assertEqual(result['status'], 'failed_assertion', (key,result))
            self.assertEqual(result['passed_vectors'], 5)

    def test_false_type_claim_cannot_override_host_shape_or_boolean_count(self):
        for pair in ([5, True], [5, 0], [5, -1], [5, 1.0], [True, 1]):
            result=self.grade(lambda doc:doc['rows'][1].update(second=[pair]))
            self.assertEqual(result['status'], 'failed_assertion')

    def test_missing_or_malformed_freshness_and_call_evidence_never_passes(self):
        for key in ('types_ok','outer_fresh','pairs_unique','pairs_disjoint','first_before','calls_attempted'):
            result=self.grade(lambda doc:doc['rows'][0].pop(key))
            self.assertEqual(result['status'], 'execution_error')
            self.assertEqual(result['vectors_observed'], 0)
        for key,value in (('outer_fresh',1),('calls_attempted',True),('calls_attempted',1),('index',True)):
            self.assertEqual(self.grade(lambda doc:doc['rows'][0].update({key:value}))['status'], 'execution_error')

    def test_duplicate_extra_partial_and_wrong_identity_results_rejected(self):
        for output in ('{}','not json','{"version":1,"version":1}',raw(self.job)['stdout']+'{}'):
            result=raw(self.job);result['stdout']=output
            self.assertEqual(self.grade(output=result)['status'], 'execution_error')
        for key,value in (('rows',[]),('profile','forged'),('request_id','bad'),('passed',True)):
            self.assertEqual(self.grade(lambda doc:doc.update({key:value}))['status'], 'execution_error')

    def test_runtime_error_separate_from_assertions_and_unexecuted_rows(self):
        result=self.grade(lambda doc:doc['rows'][0].update(status='runtime_error',error='ValueError: trusted synthetic error',calls_attempted=1))
        self.assertEqual(result['status'], 'runtime_error')
        self.assertEqual(result['passed_vectors'],5)
        self.assertEqual(result['calls_observed'],11)
        self.assertEqual(result['failure_domain'],'candidate_runtime')

    def test_timeout_cleanup_policy_and_missing_isolation_rejected(self):
        for key,value in (('timed_out',True),('output_truncated',True),('io_incomplete',True),
                           ('stderr','unexpected'),('cleanup',{}),('policy_verification',['bad'])):
            result=raw(self.job);result[key]=value
            grade=self.grade(output=result)
            self.assertEqual(grade['status'],'execution_error')
            self.assertEqual(grade['failure_domain'],'runtime_verification')
            self.assertEqual(grade['vectors_observed'],0)
        after=copy.deepcopy(self.v);del after['current_verification']
        self.assertEqual(self.grade(after=after)['status'],'execution_error')
        result=raw(self.job);result['inspection']['HostConfig']['NetworkMode']='bridge'
        self.assertEqual(self.grade(output=result)['status'],'execution_error')


if __name__=='__main__':unittest.main()
