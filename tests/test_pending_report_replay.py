"""Historical wire-codec tests only; synthetic evidence, no candidate execution."""
from contextlib import nullcontext
import copy
import hashlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch, mock_open

from evaluations import pending_report_replay as replay
from evaluations import task_manager_pending_profile as profile
from tests.test_task_manager_pending_profile import pending_files, raw
from tests.test_task_manager_profile import verification
from git_checkpoints import SafetyError


def saved_report():
    files = pending_files()
    jobs, entries = [], []
    for case in profile.cases():
        job = profile.build_job(files, case['id'])
        jobs.append(job)
        entries.append({'case_id':case['id'], 'execution':raw(job),
                        'isolation_before':verification(), 'isolation_after':verification()})
    return json.loads(json.dumps({'schema_version':1, 'status':'completed',
                                 'profile_sha256':profile.profile_hash(), 'reviewed_jobs':jobs, 'cases':entries}))


class HistoricalReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.fixture = saved_report()

    def report(self): return copy.deepcopy(self.fixture)

    def assert_denied(self, report):
        result = replay.replay_report(report)
        self.assertNotEqual(result['status'], 'historical_regrade_passed', result)
        self.assertFalse(result['execution_authorized'])
        self.assertFalse(result['fresh_runtime_verification'])
        return result

    def test_complete_wire_regrade_without_mutating_saved_evidence(self):
        report = self.report(); before = copy.deepcopy(report)
        result = replay.replay_report(report)
        self.assertEqual(result['status'], 'historical_regrade_passed', result)
        self.assertEqual(result['passed_jobs'], 8)
        self.assertEqual(sum(len(row['historical_grade']['assertions']) for row in result['cases']), 9)
        self.assertEqual(report, before)
        self.assertIs(type(report['cases'][0]['isolation_before']['identity']['policy']['host_mounts']), list)
        self.assertFalse(result['evidence_authenticated'])

    def test_native_validator_still_rejects_json_wire_and_execute_stays_blocked(self):
        report = self.report(); entry = report['cases'][0]
        for _ in range(2):
            direct = profile.grade(report['reviewed_jobs'][0],entry['execution'],entry['isolation_before'],entry['isolation_after'])
            self.assertFalse(direct['passed'])
            self.assertEqual(direct['failure_domain'], 'runtime_verification')
            replay.replay_report(report)
        self.assertEqual(profile.execute(authorized=True)['status'], 'blocked')

    def test_policy_wire_requires_all_fields_and_exact_types(self):
        for key,value in (('host_mounts',None), ('host_mounts',()), ('host_mounts',['/host']),
                          ('read_only',1), ('memory_bytes',268435456.0), ('pids',True),
                          ('network','bridge'), ('privileged',0), ('seccomp',None), ('extra',False)):
            report = self.report(); report['cases'][0]['isolation_before']['identity']['policy'][key] = value
            with self.subTest(field=key,value=value): self.assert_denied(report)
        report = self.report(); del report['cases'][0]['isolation_before']['identity']['policy']['host_mounts']
        self.assert_denied(report)

    def test_all_identity_copies_are_required_and_checked(self):
        for phase in ('isolation_before','isolation_after'):
            for key in ('identity','identity_after'):
                report = self.report(); report['cases'][0][phase][key]['policy']['network'] = 'host'
                self.assert_denied(report)
                report = self.report(); del report['cases'][0][phase][key]
                self.assert_denied(report)
            report = self.report(); report['cases'][0][phase]['current_verification']['observed_identity']['policy']['host_mounts'] = ['bad']
            self.assert_denied(report)
        report = self.report(); report['cases'][0]['execution']['identity']['policy']['read_only'] = False
        self.assert_denied(report)

    def test_missing_probe_evidence_and_identity_mismatches_never_pass(self):
        report = self.report(); checks = report['cases'][0]['isolation_before']['security_checks']; checks.pop(next(iter(checks)))
        self.assert_denied(report)
        report = self.report(); report['cases'][0]['isolation_after']['identity']['daemon_id'] = 'different'
        self.assert_denied(report)
        report = self.report(); report['cases'][0]['isolation_before']['current_verification']['status'] = 'failed'
        self.assert_denied(report)

    def test_unsafe_inspection_timeout_and_missing_cleanup_still_fail(self):
        for key,value in (('cleanup',{}), ('timed_out',True), ('exit_status',True), ('inspection',{})):
            report = self.report(); report['cases'][0]['execution'][key] = value
            self.assert_denied(report)
        report = self.report(); report['cases'][0]['execution']['inspection']['HostConfig']['NetworkMode'] = 'bridge'
        self.assert_denied(report)

    def test_job_hash_inputs_and_unknown_files_still_fail(self):
        report = self.report(); report['reviewed_jobs'][0]['request']['commands'] = [['--help']]
        self.assert_denied(report)
        report = self.report(); report['reviewed_jobs'][0]['program_sha256'] = '0'*64
        self.assert_denied(report)
        report = self.report(); report['reviewed_jobs'][0]['request']['sources']['extra.py'] = 'unsafe'
        self.assert_denied(report)

    def test_partial_reordered_or_malformed_reports_have_no_success_score(self):
        for mutate in (lambda r:r.update(status='aborted'), lambda r:r.update(schema_version=True),
                       lambda r:r.update(cases=r['cases'][:-1]), lambda r:r.update(profile_sha256='wrong'),
                       lambda r:r['cases'].reverse(), lambda r:r['cases'][0].pop('execution')):
            report = self.report(); mutate(report)
            result = self.assert_denied(report)
            self.assertNotIn('passed_jobs', result)

    def test_embedded_grade_or_approval_flags_never_replace_observations(self):
        report = self.report(); report['execution_authorized'] = True
        report['verified'] = True; report['report_path'] = 'do-not-follow'; report['source_repository'] = 'do-not-follow'
        report['cases'][0]['grade'] = {'passed':True}
        frame = json.loads(report['cases'][0]['execution']['stdout'])
        frame['observations'][0]['stdout'] = 'wrong'
        report['cases'][0]['execution']['stdout'] = json.dumps(frame)
        with patch('subprocess.Popen', side_effect=AssertionError('No process')), patch('socket.socket', side_effect=AssertionError('No network')):
            result = self.assert_denied(report)
        self.assertEqual(result['status'], 'historical_regrade_failed')
        self.assertEqual(result['passed_jobs'], 7)
        self.assertFalse(result['source_application_authorized'])

    def test_loader_explicit_hash_bounds_duplicate_keys_and_nonfinite_numbers(self):
        for data in (b'{"x":1,"x":2}', b'{"x":NaN}'):
            with patch.object(Path,'open',mock_open(read_data=data)):
                with self.assertRaises(ValueError): replay.load_report('owner-selected',hashlib.sha256(data).hexdigest())
        with patch.object(Path,'open',side_effect=AssertionError('No read on bad hash')):
            with self.assertRaises(ValueError): replay.load_report('ignored','bad')
        data = b'{}'
        with patch.object(Path,'open',mock_open(read_data=data)):
            with self.assertRaises(ValueError): replay.load_report('owner-selected','0'*64)
        with patch.object(replay,'MAX_REPORT_BYTES',1), patch.object(Path,'open',mock_open(read_data=data)):
            with self.assertRaises(ValueError): replay.load_report('owner-selected',hashlib.sha256(data).hexdigest())

    def test_cli_resource_rejection_never_reads_report(self):
        with patch('resource_readiness.workload_guard',return_value=nullcontext()), patch('resource_readiness.check_readiness',return_value={'ready':False}), patch.object(replay,'load_report',side_effect=AssertionError('No read')), patch('sys.stdout',new_callable=io.StringIO):
            self.assertEqual(replay.main(['owner-selected','--expected-sha256','0'*64]),2)

    def test_cli_historical_result_explicitly_not_fresh_or_authorized(self):
        with patch('resource_readiness.workload_guard',return_value=nullcontext()), patch('resource_readiness.check_readiness',return_value={'ready':True}), patch.object(replay,'load_report',return_value=self.report()), patch('sys.stdout',new_callable=io.StringIO) as stream:
            self.assertEqual(replay.main(['owner-selected','--expected-sha256','0'*64]),0)
        value = json.loads(stream.getvalue())
        self.assertFalse(value['fresh_runtime_verification'])
        self.assertFalse(value['execution_authorized'])
        self.assertEqual(value['source_report_sha256'],'0'*64)

    def test_busy_workload_guard_stops_cli_without_loading(self):
        with patch('resource_readiness.workload_guard',side_effect=SafetyError('Workload already active')), patch.object(replay,'load_report',side_effect=AssertionError('No read')), patch('sys.stdout',new_callable=io.StringIO) as stream:
            self.assertEqual(replay.main(['owner-selected','--expected-sha256','0'*64]),2)
        self.assertIn('Workload already active',json.loads(stream.getvalue())['error'])


if __name__ == '__main__': unittest.main()
