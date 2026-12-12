"""Pure job/grader tests with synthetic Docker evidence; never execute candidates."""
import ast
import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from evaluations import task_manager_pending_profile as profile
from evaluations import task_manager_cli_profile as old_profile
from proposal_protocol import envelope, validate_changes
from tests.test_task_manager_profile import reviewed_files, verification
from tests.test_docker_transport import FakeDocker


def pending_files():
    source = reviewed_files()
    files = {name: source[name] for name in profile.HASHES}
    proposal = (Path(__file__).resolve().parent.parent / 'pilots')/'task_manager/pending_reference_proposal.json'
    edits = envelope(proposal.read_text(), allow_line_arrays=True)
    changed = validate_changes(edits, {'main.py':['read','modify'], 'storage.py':['read']}, files, allow_line_arrays=True)
    return {**files, **changed}


def frame(job):
    """Synthetic expected observations for host-grader tests, not actual results."""
    case = next(row for row in profile.cases() if row['id'] == job['request']['case_id'])
    initial = case['initial_storage_utf8']
    data = ((None if initial is None else initial.encode()) if case['require_unchanged_bytes']
            else json.dumps(case['expected_final_json']).encode())
    return {'version':1, 'profile':profile.PROFILE, 'request_id':job['request']['request_id'],
            'case_id':case['id'], 'source_hashes':dict(profile.HASHES),
            'observations':[{'return_code':call['expected_return_code'], 'stdout':call['expected_stdout'],
                             'stderr':call['expected_stderr'], 'error':None, 'exists':data is not None,
                             'data_b64':None if data is None else base64.b64encode(data).decode('ascii')}
                            for call in case['calls']], 'entries':[] if data is None else ['tasks.json']}


def raw(job):
    doc = FakeDocker().doc
    return {'status':'completed', 'exit_status':0, 'timed_out':False, 'output_truncated':False,
            'io_incomplete':False, 'stderr':'', 'stdout':json.dumps(frame(job)),
            'policy_verification':[], 'identity':verification()['identity'], 'inspection':doc,
            'container_state':doc['State'],
            'cleanup':{'status':'removed', 'verified_absent':True, 'evidence':{'mock_absent':True}}}


class PendingProfileTests(unittest.TestCase):
    def setUp(self):
        self.files = pending_files()
        self.job = profile.build_job(self.files, 'mixed_pending')
        self.v = verification()

    def grade(self, document=None, job=None, before=None, after=None):
        selected = self.job if job is None else job
        return profile.grade(selected, raw(self.job) if document is None else document,
                             self.v if before is None else before, self.v if after is None else after)

    def mutate_frame(self, change, job=None):
        selected = self.job if job is None else job
        body = frame(selected); change(body)
        document = raw(selected); document['stdout'] = json.dumps(body)
        return self.grade(document, selected)

    def test_eight_jobs_nine_calls_synthetic_grading_and_program_syntax(self):
        cases = profile.cases()
        self.assertEqual(len(cases), 8)
        self.assertEqual(sum(len(row['calls']) for row in cases), 9)
        for case in cases:
            with self.subTest(case=case['id']):
                job = profile.build_job(self.files, case['id'])
                self.assertEqual(profile.validate_job(job), case)
                result = self.grade(raw(job), job=job)
                self.assertTrue(result['passed'], result)
                self.assertEqual(len(result['assertions']), len(case['calls']))
                ast.parse(job['program'])  # Parse trusted wrapper as data, never exec/import.

    def test_worker_materialization_changes_only_two_reviewed_literals(self):
        original = profile.WORKER.read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(), profile.BASE_WORKER_SHA256)
        expected = original.decode().replace(old_profile.HASHES['main.py'], profile.HASHES['main.py'], 1).replace(old_profile.PROFILE, profile.PROFILE, 1)
        self.assertEqual(profile.worker_text(), expected)
        self.assertEqual(profile.WORKER.read_bytes(), original)
        self.assertNotIn('expected_stdout', self.job['program'])
        self.assertNotIn('expected_final_json', self.job['program'])
        self.assertNotIn('Expecting property name enclosed', self.job['program'])

    def test_base_worker_drift_oversize_or_ambiguous_literals_fail_closed(self):
        original = profile.WORKER.read_bytes()
        for data in (original+b' ', b'x'*100001):
            with patch.object(Path, 'open', return_value=io.BytesIO(data)):
                with self.assertRaisesRegex(ValueError, 'base worker changed'): profile.worker_text()
        for data in (original.replace(old_profile.PROFILE.encode(), b'unknown'),
                     original+old_profile.HASHES['main.py'].encode()):
            # Trusted mock bypasses only the byte pin to exercise count rejection.
            with patch.object(profile, 'BASE_WORKER_SHA256', hashlib.sha256(data).hexdigest()), patch.object(Path, 'open', return_value=io.BytesIO(data)):
                with self.assertRaisesRegex(ValueError, 'missing or ambiguous'): profile.worker_text()

    def test_default_deny_no_worker_import_or_native_effects(self):
        with patch('subprocess.Popen', side_effect=AssertionError('No process')), patch('socket.socket', side_effect=AssertionError('No network')):
            self.assertEqual(profile.execute(self.job, authorized=True)['status'], 'blocked')
            self.assertFalse(profile.execute()['candidate_executed'])
            profile.validate_job(self.job)
        self.assertNotIn('evaluations.task_manager_cli_worker', sys.modules)

    def test_only_two_exact_sources_no_paths_test_modules_or_hash_overrides(self):
        for name in self.files:
            bad = dict(self.files); bad[name] += '\n'
            with self.assertRaises(ValueError): profile.build_job(bad, 'mixed_pending')
        for name in ('../main.py', '/tmp/main.py', 'test_storage.py', 'README.md', 'docker.sock'):
            with self.assertRaises(ValueError): profile.build_job({**self.files, name:'unreviewed'}, 'mixed_pending')
        for bad in ({}, {'main.py':self.files['main.py']}, {'main.py':None, 'storage.py':self.files['storage.py']}):
            with self.assertRaises(ValueError): profile.build_job(bad, 'mixed_pending')

    def test_old_profile_unchanged_rejects_pending_candidate(self):
        with self.assertRaises(ValueError): old_profile.validate_files(self.files)
        old_sources = {n:t for n,t in reviewed_files().items() if n in old_profile.HASHES}
        old = old_profile.build_job(old_sources, 'complete_and_list')
        old_profile.validate_job(old)
        self.assertEqual(len(old_profile.cases()), 5)
        self.assertEqual(old_profile.execute()['status'], 'blocked')
        self.assertEqual(old_profile.profile_hash(), '522d0e5e14d4ec3a6d8c0c6dd8c96ab95bb02f80c3f9dad01192736f29262fa9')

    def test_fixed_input_only_no_arbitrary_arguments_or_case_selection(self):
        for case in ('unknown', [], None):
            with self.assertRaises(ValueError): profile.build_job(self.files, case)
        for commands in ([['--file','/etc/passwd','list']], [['--help']], [['add','new']], [['complete','a']], [['list'],['list']], []):
            bad = copy.deepcopy(self.job); bad['request']['commands'] = commands
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')
        for key, value in (('fixture_b64','e30='), ('version',True), ('request_id','bad'), ('case_id','missing'), ('source_hashes',{}), ('sources',{})):
            bad = copy.deepcopy(self.job); bad['request'][key] = value
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')
        bad = copy.deepcopy(self.job); bad['request']['path'] = '/tmp/other'
        self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')

    def test_job_profile_program_image_and_disabled_authorization_binding(self):
        for key, value in (('image','python:latest'), ('profile_sha256','changed'), ('base_worker_sha256','changed'), ('execution_authorized',True)):
            bad = copy.deepcopy(self.job); bad[key] = value
            with self.assertRaises(ValueError): profile.validate_job(bad)
        bad = copy.deepcopy(self.job); bad['program'] += '\nprint("spoof")'
        bad['program_sha256'] = hashlib.sha256(bad['program'].encode()).hexdigest()
        with self.assertRaises(ValueError): profile.validate_job(bad)
        for bad in ({}, {**self.job,'approved':True}):
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')

    def test_manifest_byte_pin_and_input_provider_drift(self):
        data = profile.CASE_FILE.read_bytes()
        with patch.object(Path, 'open', return_value=io.BytesIO(data+b' ')):
            with self.assertRaisesRegex(ValueError, 'manifest changed'): profile.cases()
        changed = profile.fixed_cli_inputs(); changed['mixed_pending']['commands'] = [['list']]
        with patch.object(profile, 'fixed_cli_inputs', return_value=changed):
            with self.assertRaisesRegex(ValueError, 'inputs differ'): profile.cases()

    def test_manifest_schema_checks_independent_of_pin(self):
        for mutate in (lambda rows:rows[0].update(extra=True), lambda rows:rows[0]['calls'][0].update(expected_return_code=True),
                       lambda rows:rows[0].update(id=rows[1]['id']), lambda rows:rows[0].update(expected_storage_exists=1)):
            rows = profile.cases(); mutate(rows); data = json.dumps(rows).encode()
            with patch.object(profile, 'CASE_SHA256', hashlib.sha256(data).hexdigest()), patch.object(Path, 'open', return_value=io.BytesIO(data)):
                with self.assertRaises(ValueError): profile.cases()

    def test_forged_success_malformed_frames_and_missing_observations(self):
        mutations = (lambda f:f.update(passed=True), lambda f:f.update(profile='other'), lambda f:f.update(request_id='0'*32),
                     lambda f:f.update(source_hashes={}), lambda f:f.update(observations=[]), lambda f:f.update(version=True),
                     lambda f:f['observations'][0].update(return_code=True), lambda f:f['observations'][0].update(exists=1),
                     lambda f:f['observations'][0].update(data_b64='not base64'))
        for mutate in mutations:
            self.assertEqual(self.mutate_frame(mutate)['failure_domain'], 'result_protocol')
        for text in ('{', raw(self.job)['stdout']+'\n{}', '{"version":1,"version":1}', 'NaN'):
            document = raw(self.job); document['stdout'] = text
            self.assertEqual(self.grade(document)['failure_domain'], 'result_protocol')

    def test_wrong_output_return_or_storage_bytes_fail_assertions(self):
        for key,value in (('stdout','forged success'), ('stderr','noise'), ('return_code',1)):
            self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update({key:value}))['status'], 'failed_assertion')
        # Same JSON meaning, changed serialization must still fail unchanged-byte cases.
        data = base64.b64encode(json.dumps(json.loads(profile.cases()[0]['initial_storage_utf8'])).encode()).decode()
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(data_b64=data))['status'], 'failed_assertion')

    def test_completion_state_checked_after_each_call_not_only_last(self):
        job = profile.build_job(self.files, 'complete_then_pending')
        original = job['request']['fixture_b64']
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(data_b64=original), job)['status'], 'failed_assertion')
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][1].update(data_b64=original), job)['status'], 'failed_assertion')

    def test_absent_file_and_scratch_inventory_are_independently_checked(self):
        job = profile.build_job(self.files, 'absent_storage')
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(exists=True,data_b64='W10='), job)['status'], 'failed_assertion')
        for entries in (['tasks.json','.tasks-left.tmp'], ['/etc/passwd']):
            self.assertEqual(self.mutate_frame(lambda f:f.update(entries=entries))['status'], 'failed_assertion')
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(exists=False,data_b64='W10='))['failure_domain'], 'result_protocol')

    def test_runtime_error_is_separate_from_policy_and_assertion_failure(self):
        failed = self.mutate_frame(lambda f:f['observations'][0].update(error='PermissionError', return_code=None))
        self.assertEqual(failed['status'], 'runtime_error')
        self.assertEqual(failed['failure_domain'], 'runtime')
        self.assertEqual(failed['runtime_errors'], ['PermissionError'])

    def test_output_and_storage_limits(self):
        huge = base64.b64encode(b'x'*16385).decode()
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(data_b64=huge))['failure_domain'], 'result_protocol')
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(stdout='x'*8193))['failure_domain'], 'result_protocol')
        job = profile.build_job(self.files, 'complete_then_pending')
        def too_much(frame):
            for row in frame['observations']: row['stdout'] = 'x'*5000
        self.assertEqual(self.mutate_frame(too_much, job)['failure_domain'], 'result_protocol')

    def test_missing_probes_identity_and_unsafe_inspections_fail_closed(self):
        missing = copy.deepcopy(self.v); missing['security_checks'].pop(next(iter(missing['security_checks'])))
        self.assertEqual(self.grade(before=missing)['failure_domain'], 'runtime_verification')
        self.assertEqual(self.grade(before={})['failure_domain'], 'runtime_verification')
        changed = copy.deepcopy(self.v); changed['identity']['daemon_id'] = 'changed'
        self.assertEqual(self.grade(after=changed)['failure_domain'], 'runtime_verification')
        for section,key,value in (('HostConfig','NetworkMode','bridge'), ('HostConfig','Privileged',True),
                                  ('Config','User','0:0'), ('Config','Cmd',['-c','unsafe'])):
            document = raw(self.job); document['inspection'][section][key] = value
            self.assertEqual(self.grade(document)['failure_domain'], 'runtime_verification')

    def test_timeout_output_and_cleanup_evidence_fail_closed(self):
        for key,value in (('timed_out',True), ('output_truncated',True), ('io_incomplete',True), ('exit_status',1),
                          ('stderr','noise'), ('policy_verification',['bad']), ('cleanup',{}), ('inspection',{})):
            document = raw(self.job); document[key] = value
            self.assertEqual(self.grade(document)['failure_domain'], 'runtime_verification')
        document = raw(self.job); document['container_state']['OOMKilled'] = True
        self.assertEqual(self.grade(document)['failure_domain'], 'runtime_verification')

    def test_inputs_jobs_and_grading_have_no_shared_mutation(self):
        original = copy.deepcopy(self.job); document = raw(self.job); saved = copy.deepcopy(document)
        self.grade(document)
        self.assertEqual(self.job, original); self.assertEqual(document, saved)
        files = dict(self.files); job = profile.build_job(files, 'mixed_pending'); files['main.py'] = 'changed'
        self.assertEqual(job['request']['sources']['main.py'], self.files['main.py'])
        cases = profile.cases(); cases[0]['calls'][0]['expected_stdout'] = 'changed'
        self.assertNotEqual(profile.cases()[0]['calls'][0]['expected_stdout'], 'changed')

    def test_saved_json_tuple_loss_fails_closed_without_repair(self):
        # Regression for actual post-run report replay; not a native isolation probe.
        self.assertTrue(self.grade()['passed'])
        saved = json.loads(json.dumps(self.v))
        self.assertIs(type(self.v['identity']['policy']['host_mounts']), tuple)
        self.assertIs(type(saved['identity']['policy']['host_mounts']), list)
        document = json.loads(json.dumps(raw(self.job)))
        result = self.grade(document, before=saved, after=copy.deepcopy(saved))
        self.assertFalse(result['passed'])
        self.assertEqual(result['failure_domain'], 'runtime_verification')
        self.assertIn('Image/policy evidence mismatch', result['reason'])


if __name__ == '__main__': unittest.main()
