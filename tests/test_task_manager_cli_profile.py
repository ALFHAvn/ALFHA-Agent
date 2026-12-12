"""CLI-profile host mocks only. Never import/execute worker or candidate modules."""
import ast
import base64
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluations import task_manager_cli_profile as profile
from tests.test_task_manager_profile import reviewed_files, verification
from tests.test_docker_transport import FakeDocker


def frame(job):
    """Synthetic observations for grader tests, not candidate execution results."""
    request=job['request']
    case=next(c for c in profile.cases() if c['id']==request['case_id'])
    initial=case['initial_storage_utf8']
    data=(None if initial is None else initial.encode()) if case['require_unchanged_bytes'] else json.dumps(case['expected_final_json']).encode()
    return {'version':1,'profile':profile.PROFILE,'request_id':request['request_id'],
        'case_id':request['case_id'],'source_hashes':dict(profile.HASHES),
        'observations':[{'return_code':c['expected_return_code'],'stdout':c['expected_stdout'],
            'stderr':c['expected_stderr'],'error':None,'exists':data is not None,
            'data_b64':None if data is None else base64.b64encode(data).decode('ascii')} for c in case['calls']],
        'entries':[] if data is None else ['tasks.json']}


def raw(job):
    doc=FakeDocker().doc
    return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
        'io_incomplete':False,'stderr':'','stdout':json.dumps(frame(job)),
        'policy_verification':[],'identity':verification()['identity'],
        'inspection':doc,'container_state':doc['State'],
        'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock_absent':True}}}


class TaskManagerCLIProfileTests(unittest.TestCase):
    def setUp(self):
        source=reviewed_files()
        self.files={name:source[name] for name in profile.HASHES}
        self.job=profile.build_job(self.files,'complete_and_list')
        self.v=verification()

    def grade(self,document=None,job=None,before=None,after=None):
        return profile.grade(job or self.job,document or raw(self.job),before or self.v,after or self.v)

    def mutate_frame(self,change,job=None):
        selected=job or self.job;document=raw(selected);body=frame(selected);change(body)
        document['stdout']=json.dumps(body)
        return self.grade(document,job=selected)

    def test_five_fixed_cases_eight_calls_and_synthetic_grades(self):
        cases=profile.cases()
        self.assertEqual(len(cases),5)
        self.assertEqual(sum(len(c['calls']) for c in cases),8)
        for case in cases:
            job=profile.build_job(self.files,case['id'])
            result=self.grade(raw(job),job=job)
            self.assertEqual(result['status'],'passed',result)
            self.assertEqual(len(result['assertions']),len(case['calls']))
            ast.parse(job['program'])  # Trusted wrapper syntax only; no exec/import.

    def test_default_deny_no_native_runner_or_worker_import(self):
        import sys
        with patch('subprocess.Popen',side_effect=AssertionError('No process execution')):
            self.assertEqual(profile.execute(self.job,authorized=True)['status'],'blocked')
            self.assertFalse(profile.execute()['candidate_executed'])
            profile.validate_job(self.job)
        self.assertNotIn('evaluations.task_manager_cli_worker',sys.modules)

    def test_only_exact_modules_no_paths_extra_files_or_trust_overrides(self):
        for name in self.files:
            files=dict(self.files);files[name]+='\n'
            with self.assertRaises(ValueError):profile.build_job(files,'complete_and_list')
        for name in ('test_storage.py','../storage.py','/tmp/main.py','docker.sock'):
            files={**self.files,name:'print("unsafe")'}
            with self.assertRaises(ValueError):profile.build_job(files,'complete_and_list')
        with self.assertRaises(ValueError):profile.build_job({'storage.py':self.files['storage.py']},'complete_and_list')
        with self.assertRaises(ValueError):profile.build_job(self.files,'arbitrary')

    def test_fixed_argv_and_fixture_cannot_select_paths_or_options(self):
        for commands in ([['--file','/etc/passwd','complete','b']],[['--help']],
                         [['complete','outside']], [['list'],['list']],[] ):
            job=copy.deepcopy(self.job);job['request']['commands']=commands
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        for field,value in (('fixture_b64','e30='),('request_id','bad'),('version',True),
                            ('case_id','unknown'),('source_hashes',{}),('sources',{})):
            job=copy.deepcopy(self.job);job['request'][field]=value
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        job=copy.deepcopy(self.job);job['request']['path']='/tmp/other'
        self.assertEqual(self.grade(job=job)['status'],'execution_error')

    def test_image_policy_program_and_false_authorization_bindings(self):
        import hashlib
        for field,value in (('image','python:latest'),('execution_authorized',True),('profile_sha256','bad')):
            job=copy.deepcopy(self.job);job[field]=value
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        job=copy.deepcopy(self.job);job['program']+='\nprint("spoof")'
        job['program_sha256']=hashlib.sha256(job['program'].encode()).hexdigest()
        self.assertEqual(self.grade(job=job)['status'],'execution_error')
        self.assertNotIn('expected_stdout',self.job['program'])
        self.assertNotIn('expected_final_json',self.job['program'])
        self.assertEqual(set(self.job['request']['sources']),{'storage.py','main.py'})

    def test_case_manifest_byte_mutation_fails_closed(self):
        data=profile.CASE_FILE.read_bytes()
        import io
        with patch.object(Path,'open',return_value=io.BytesIO(data+b' ')):
            with self.assertRaisesRegex(ValueError,'manifest changed'):profile.cases()

    def test_reported_success_does_not_replace_independent_state_grading(self):
        original=self.job['request']['fixture_b64']
        result=self.mutate_frame(lambda body:body['observations'][0].update(data_b64=original))
        self.assertEqual(result['status'],'failed_assertion')
        for field,value in (('stdout','Completed: wrong\n'),('stderr','unexpected'),('return_code',1)):
            result=self.mutate_frame(lambda body:body['observations'][0].update({field:value}))
            self.assertEqual(result['status'],'failed_assertion')

    def test_nonexistent_storage_and_invalid_bytes_are_independently_checked(self):
        job=profile.build_job(self.files,'absent_storage')
        result=self.mutate_frame(lambda body:body['observations'][0].update(exists=True,data_b64='W10='),job=job)
        self.assertEqual(result['status'],'failed_assertion')
        job=profile.build_job(self.files,'invalid_storage_shape')
        result=self.mutate_frame(lambda body:body['observations'][0].update(data_b64='eyB9'),job=job)
        self.assertEqual(result['status'],'failed_assertion')  # Same JSON value, changed raw bytes.

    def test_malformed_frames_extra_fields_output_or_missing_rows_fail(self):
        for mutation in (lambda f:f.update(passed=True),lambda f:f.update(request_id='0'*32),
                         lambda f:f.update(observations=[]),lambda f:f.update(version=True),
                         lambda f:f['observations'][0].update(return_code=True),
                         lambda f:f['observations'][0].update(data_b64='not base64'),
                         lambda f:f['observations'][0].update(stdout='x'*8193)):
            self.assertEqual(self.mutate_frame(mutation)['status'],'execution_error')
        for text in ('{',raw(self.job)['stdout']+'\n{}','{"version":1,"version":1}', 'NaN'):
            document=raw(self.job);document['stdout']=text
            self.assertEqual(self.grade(document)['status'],'execution_error')

    def test_runtime_failure_separate_from_failed_assertion(self):
        result=self.mutate_frame(lambda f:f['observations'][0].update(error='PermissionError',return_code=None))
        self.assertEqual(result['status'],'runtime_error')
        self.assertEqual(result['runtime_errors'],['PermissionError'])
        self.assertEqual(result['failure_domain'],'runtime')
        self.assertEqual(result['policy_decision'],'accepted_exact_sources_and_fixed_inputs')

    def test_failure_domains_distinguish_policy_verification_protocol_and_behavior(self):
        job=copy.deepcopy(self.job);job['request']['commands']=[['--help']]
        rejected=self.grade(job=job)
        self.assertEqual(rejected['failure_domain'],'job_policy')
        self.assertEqual(rejected['policy_decision'],'not_established')
        document=raw(self.job);document['cleanup']={}
        self.assertEqual(self.grade(document)['failure_domain'],'runtime_verification')
        document=raw(self.job);document['stdout']='{'
        self.assertEqual(self.grade(document)['failure_domain'],'result_protocol')
        self.assertEqual(self.mutate_frame(lambda f:f['observations'][0].update(stdout='wrong'))['failure_domain'],
                         'functional_assertion')

    def test_timeout_output_incomplete_and_cleanup_failures(self):
        for field,value in (('timed_out',True),('output_truncated',True),('io_incomplete',True),
                            ('exit_status',1),('stderr','noise'),('cleanup',{}),('policy_verification',['bad'])):
            document=raw(self.job);document[field]=value
            self.assertEqual(self.grade(document)['status'],'execution_error')
        self.assertEqual(self.mutate_frame(lambda f:f.update(entries=['tasks.json','.tasks-left.tmp']))['status'],'failed_assertion')
        self.assertEqual(self.mutate_frame(lambda f:f.update(entries=['/etc/passwd']))['status'],'failed_assertion')

    def test_missing_probe_runtime_identity_or_unsafe_inspection_fails_closed(self):
        before=copy.deepcopy(self.v);before['security_checks'].pop(next(iter(before['security_checks'])))
        self.assertEqual(self.grade(before=before)['status'],'execution_error')
        after=copy.deepcopy(self.v);after['identity']['daemon_id']='changed'
        self.assertEqual(self.grade(after=after)['status'],'execution_error')
        for section,field,value in (('HostConfig','NetworkMode','bridge'),('HostConfig','Privileged',True),
                                    ('Config','User','0:0'),('Config','Cmd',['-c','unsafe'])):
            document=raw(self.job);document['inspection'][section][field]=value
            self.assertEqual(self.grade(document)['status'],'execution_error')

    def test_input_and_job_mutations_do_not_modify_host_or_shared_state(self):
        original=copy.deepcopy(self.job)
        document=raw(self.job);saved=copy.deepcopy(document)
        self.grade(document)
        self.assertEqual(document,saved);self.assertEqual(self.job,original)
        files=dict(self.files);job=profile.build_job(files,'complete_and_list');files['main.py']='changed'
        self.assertEqual(job['request']['sources']['main.py'],self.files['main.py'])
        first=profile.cases();first[0]['calls'][0]['expected_return_code']=99
        self.assertEqual(profile.cases()[0]['calls'][0]['expected_return_code'],0)


if __name__=='__main__':unittest.main()
