"""Exact-profile mocks only. Never imports or executes container/candidate code."""
import base64
from contextlib import contextmanager
import copy
import hashlib
import json
from pathlib import Path
import posixpath
import unittest
from unittest.mock import patch

from evaluations import task_manager_profile as profile
from evaluations.task_manager_filesystem import check_event
from evaluations.execution_backend import ContainerPolicy,PROBES
from evaluations.functional_harness import make_request
from task_manager_preparation import proposed_ranges
from tests.test_docker_transport import FakeDocker
from tests.test_execution_backend import IMAGE_ID
from evaluations.docker_transport import DockerTransport, IsolationError
from git_checkpoints import SafetyError

ROOT=Path(__file__).resolve().parent.parent


def reviewed_files():
    root=ROOT/'pilots/task_manager'
    files={n:(root/n).read_text(encoding='utf-8') for n in profile.HASHES}
    fixture=json.loads((root/'review_example.json').read_text())
    selection=proposed_ranges(files)['selections'][0]
    lines=files['storage.py'].split('\n')
    lines[selection['start_line']-1:selection['end_line']]=fixture['function_lines']
    files['storage.py']='\n'.join(lines)
    files['test_storage.py']=files['test_storage.py'].replace('from storage import add_task, load_tasks, save_tasks',
        'from storage import add_task, load_tasks, save_tasks, complete_task').replace("if __name__ == '__main__':",
        '\n'.join(fixture['appended_test_lines'])+"\n\n\nif __name__ == '__main__':")
    return files


def verification():
    base=ROOT/'evaluations'
    probe_hash=hashlib.sha256((base/'verify_docker_isolation.py').read_bytes()).hexdigest()
    identity={'image':profile.PINNED_IMAGE,'image_id':IMAGE_ID,'daemon_id':'mock-daemon',
        'endpoint':next(iter(profile.LOCAL_ENDPOINTS)),'server_version':'mock','kernel':'mock','cgroup_version':'2',
        'docker_cli':'mock-cli','policy_validator_sha256':hashlib.sha256((base/'execution_backend.py').read_bytes()).hexdigest(),
        'transport_sha256':hashlib.sha256((base/'docker_transport.py').read_bytes()).hexdigest(),
        'policy':ContainerPolicy().plan(profile.PINNED_IMAGE)}
    return {'verified':True,'identity':identity,'identity_after':copy.deepcopy(identity),'identity_unchanged':True,
        'probe_runner_sha256':probe_hash,'security_checks':{
        name:{'status':'passed','evidence':{'mock':True}} for name in PROBES},
        'current_verification':{'status':'passed','identity_differences':[],
            'observed_identity':copy.deepcopy(identity),'probe_source_sha256':probe_hash}}


def observations(job):
    """Host test double, not candidate results. No function invocation."""
    request=job['request'];case=next(c for c in profile.cases() if c['id']==request['case_id'])
    expected_bytes=case['fixture'] if case['unchanged_bytes'] else profile._encoded(case['expected'])
    row={'returned':None if case['error'] else case['id'] in ('complete','repeated','already_complete'),
        'error':case['error'],'exists':expected_bytes is not None,
        'data_b64':None if expected_bytes is None else base64.b64encode(expected_bytes).decode('ascii')}
    return {'version':1,'profile':profile.PROFILE,'request_id':request['request_id'],
        'case_id':request['case_id'],'source_sha256':request['source_sha256'],
        'observations':[copy.deepcopy(row) for _ in case['ids']],
        'entries':[] if expected_bytes is None else ['tasks.json']}


def raw(job):
    document=FakeDocker().doc
    return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
        'io_incomplete':False,'stderr':'','stdout':json.dumps(observations(job)),
        'policy_verification':[],'identity':verification()['identity'],
        'inspection':document,'container_state':document['State'],
        'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock_absent':True}}}


class TaskManagerProfileTests(unittest.TestCase):
    def setUp(self):
        self.files=reviewed_files();self.job=profile.build_job(self.files,'complete');self.v=verification()

    def grade(self,result=None,job=None,before=None,after=None):
        return profile.grade(job or self.job,result or raw(self.job),before or self.v,after or self.v)

    def test_exact_reviewed_files_and_all_fixed_case_mock_grades(self):
        self.assertEqual(profile.validate_files(self.files),self.files)
        for case in profile.cases():
            job=profile.build_job(self.files,case['id'])
            grade=profile.grade(job,raw(job),self.v,self.v)
            self.assertEqual(grade['status'],'passed',grade)
            self.assertEqual(len(grade['observations']),len(case['ids']))

    def test_default_deny_and_mock_permits_never_enable_native_execution(self):
        with patch('subprocess.Popen',side_effect=AssertionError('No process execution')):
            self.assertEqual(profile.execute(self.files)['status'],'blocked')
            self.assertEqual(profile.simulate(self.job,raw(self.job),self.v,self.v)['status'],'blocked')
            permit=profile.MockPermit(self.job)
            result=profile.simulate(self.job,raw(self.job),self.v,self.v,permit)
        self.assertFalse(result['candidate_executed'])
        self.assertEqual(result['mode'],'mock_only')
        self.assertEqual(result['simulated_grade']['status'],'passed')
        self.assertTrue(result['authorization_expired'])
        self.assertEqual(profile.simulate(self.job,raw(self.job),self.v,self.v,permit)['status'],'blocked')
        self.assertEqual(profile.simulate(self.job,raw(self.job),self.v,self.v,{'binding':'saved'})['status'],'blocked')

    def test_exact_hash_paths_files_and_no_runtime_trust_override(self):
        for name in self.files:
            changed=dict(self.files);changed[name]+='\n'
            with self.assertRaises(ValueError):profile.build_job(changed,'complete')
        for name in ('../storage.py','/tmp/storage.py','extra.py','docker.sock'):
            changed=dict(self.files);changed[name]='arbitrary'
            with self.assertRaises(ValueError):profile.build_job(changed,'complete')
        changed=dict(self.files);del changed['README.md']
        with self.assertRaises(ValueError):profile.build_job(changed,'complete')
        with self.assertRaises(ValueError):profile.build_job(self.files,'arbitrary')

    def test_job_request_fixture_program_and_profile_binding(self):
        for field,value in (('ids',['outside']),('fixture_b64','e30='),('source','print("unsafe")'),
                            ('source_sha256','bad'),('request_id','bad'),('version',True),('case_id','unknown')):
            job=copy.deepcopy(self.job);job['request'][field]=value
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        for field,value in (('profile_sha256','bad'),('execution_authorized',True),('image','python:latest')):
            job=copy.deepcopy(self.job);job[field]=value
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        job=copy.deepcopy(self.job);job['program']+='\nprint("spoof")'
        job['program_sha256']=hashlib.sha256(job['program'].encode()).hexdigest()
        self.assertEqual(self.grade(job=job)['status'],'execution_error')

    def test_stale_changed_and_wrong_type_permits_fail_closed(self):
        now=[0.0];permit=profile.MockPermit(self.job,clock=lambda:now[0]);now[0]=61
        result=profile.simulate(self.job,raw(self.job),self.v,self.v,permit)
        self.assertEqual(result['status'],'blocked');self.assertTrue(result['authorization_expired'])
        permit=profile.MockPermit(self.job);changed=copy.deepcopy(self.job);changed['request']['ids']=['wrong']
        self.assertEqual(profile.simulate(changed,raw(self.job),self.v,self.v,permit)['status'],'blocked')
        permit=profile.MockPermit(self.job)
        with patch.object(profile,'profile_hash',return_value='changed'):
            self.assertEqual(profile.simulate(self.job,raw(self.job),self.v,self.v,permit)['status'],'blocked')

    def test_missing_failed_or_changed_isolation_evidence(self):
        for mutate in (lambda v:v.pop('verified'),lambda v:v['security_checks'].pop(PROBES[0]),
            lambda v:v['security_checks'][PROBES[0]].update(evidence=None),
            lambda v:v['current_verification'].update(identity_differences=['unexpected']),
            lambda v:v['identity'].update(image='python:latest'),
            lambda v:v['identity']['policy'].update(network='bridge'),
            lambda v:v['identity'].pop('daemon_id'),
            lambda v:v.pop('identity_after'),
            lambda v:v['current_verification'].pop('probe_source_sha256'),
            lambda v:v['current_verification'].pop('observed_identity')):
            v=copy.deepcopy(self.v);mutate(v)
            self.assertEqual(self.grade(after=v)['status'],'execution_error')
        v=copy.deepcopy(self.v);v['identity']['daemon_id']='changed'
        v['current_verification']['observed_identity']=copy.deepcopy(v['identity'])
        self.assertEqual(self.grade(after=v)['status'],'execution_error')

    def test_inspection_entrypoint_and_exit_mismatches_are_rejected(self):
        for mutate in (lambda r:r.pop('inspection'),lambda r:r['inspection']['HostConfig'].update(NetworkMode='bridge'),
                       lambda r:r['inspection']['Config'].update(Cmd=['unsafe']),
                       lambda r:r['container_state'].update(OOMKilled=True),
                       lambda r:r['inspection']['HostConfig'].update(ShmSize=999)):
            result=raw(self.job);mutate(result)
            self.assertEqual(self.grade(result)['status'],'execution_error')

    def test_unscoped_directory_entries_and_invalid_state_json(self):
        result=raw(self.job);frame=observations(self.job);frame['entries']=['../outside']
        result['stdout']=json.dumps(frame)
        self.assertEqual(self.grade(result)['status'],'execution_error')
        frame=observations(self.job);frame['observations'][0]['data_b64']=base64.b64encode(b'{').decode()
        result['stdout']=json.dumps(frame)
        self.assertEqual(self.grade(result)['status'],'failed_assertion')

    def test_timeout_transport_cleanup_output_and_policy_failures(self):
        for field,value in (('timed_out',True),('output_truncated',True),('io_incomplete',True),
                            ('exit_status',1),('exit_status',True),('stderr','unexpected'),
                            ('policy_verification',['network mismatch']),('status','transport_error')):
            result=raw(self.job);result[field]=value
            self.assertEqual(self.grade(result)['status'],'execution_error')
        for cleanup in ({},{'status':'unverified','verified_absent':False},
                        {'status':'removed','verified_absent':True}):
            result=raw(self.job);result['cleanup']=cleanup
            self.assertEqual(self.grade(result)['status'],'execution_error')

    def test_malformed_duplicate_extra_and_incomplete_observations(self):
        for text in ('{','{}','{}\n{}','{"version":1,"version":1}','NaN',' '*65537):
            result=raw(self.job);result['stdout']=text
            self.assertEqual(self.grade(result)['status'],'execution_error')
        for mutate in (lambda f:f.update(request_id='wrong'),lambda f:f.update(version=True),
                       lambda f:f.update(observations=[]),lambda f:f.update(status='passed'),
                       lambda f:f['observations'][0].update(returned=1),
                       lambda f:f['observations'][0].update(data_b64='!!!!'),
                       lambda f:f['observations'][0].update(extra='passed')):
            frame=observations(self.job);mutate(frame);result=raw(self.job);result['stdout']=json.dumps(frame)
            self.assertEqual(self.grade(result)['status'],'execution_error')

    def test_failed_assertions_and_wrong_state_do_not_pass(self):
        for mutate in (lambda f:f['observations'][0].update(returned=False),
                       lambda f:f.update(entries=['tasks.json','.tasks-leftover.tmp']),
                       lambda f:f['observations'][0].update(data_b64=base64.b64encode(b'[]').decode())):
            frame=observations(self.job);mutate(frame);result=raw(self.job);result['stdout']=json.dumps(frame)
            self.assertEqual(self.grade(result)['status'],'failed_assertion')
        frame=observations(self.job);frame['observations'][0]['error']='ValueError'
        result=raw(self.job);result['stdout']=json.dumps(frame)
        self.assertEqual(self.grade(result)['status'],'runtime_error')

    def test_repeated_missing_invalid_and_absent_cases_grade_actual_bytes(self):
        for case_id in ('repeated','missing','invalid_json','absent'):
            job=profile.build_job(self.files,case_id);result=raw(job);frame=observations(job)
            if case_id=='repeated':frame['observations'].pop()
            elif case_id=='absent':frame['observations'][0].update(exists=True,data_b64='W10=')
            else:frame['observations'][0]['data_b64']='W10='
            result['stdout']=json.dumps(frame)
            self.assertFalse(profile.grade(job,result,self.v,self.v)['passed'])

    def test_worker_is_only_read_as_text_and_expected_results_stay_on_host(self):
        self.assertNotIn('expected',self.job['request'])
        self.assertNotIn(str(ROOT),self.job['program'])
        self.assertIn("sys.platform!='linux'",self.job['program'])
        self.assertIn('sys.addaudithook(audit)',self.job['program'])
        self.assertLess(len(self.job['program'].encode()),100000)
        with self.assertRaises(ValueError):make_request('task_manager_completion',self.files['storage.py'])

    def test_native_transport_owns_workload_guard_without_outer_nesting(self):
        # Exercise the real transport's guard branch, but replace its entire
        # execution body: no Docker commands, probes or candidates may run.
        held=[False]
        @contextmanager
        def guard(kind):
            if held[0]:raise SafetyError('Non-reentrant fixture guard already held')
            held[0]=True
            try:yield
            finally:held[0]=False
        with patch('evaluations.docker_transport.shutil.which',return_value='mock-docker.exe'):
            transport=DockerTransport(profile.PINNED_IMAGE)
        with (patch('resource_readiness.workload_guard',guard),
              patch.object(transport,'_run_controlled',return_value={'status':'mock_body_only'}) as body):
            with guard('regression'):
                with self.assertRaises(IsolationError) as caught:transport.run_controlled('unused fixture data')
                self.assertEqual(caught.exception.failure['category'],'workload_unavailable')
                body.assert_not_called()
            self.assertEqual(transport.run_controlled('unused fixture data')['status'],'mock_body_only')
            body.assert_called_once()
        self.assertFalse(held[0])


class FilesystemDecisionTests(unittest.TestCase):
    root='/tmp/alfha-tm-fixed'
    def check(self,event,args):
        return check_event(event,args,self.root,lambda p:posixpath.normpath(p))

    def test_scoped_read_write_replace_and_listing_decisions(self):
        path=self.root+'/tasks.json';temp=self.root+'/.tasks-123.tmp'
        for event,args in [('open',(path,'r',0)),('open',(temp,'w',1)),
                           ('os.rename',(temp,path,-1,-1)),('os.remove',(temp,-1)),
                           ('os.listdir',(self.root,)),('tempfile.mkstemp',(temp,))]:
            self.check(event,args)

    def test_outside_sibling_traversal_fd_symlink_network_process_denied(self):
        for path in ('/etc/passwd','/tmp/alfha-tm-fixed-sibling/tasks.json',self.root+'/../outside',3):
            with self.assertRaises(PermissionError):self.check('open',(path,'r',0))
        for event in ('os.symlink','os.link','os.chdir','os.exec','socket.connect','subprocess.Popen','ctypes.dlopen'):
            with self.assertRaises(PermissionError):self.check(event,())
        with self.assertRaises(PermissionError):self.check('os.rename',(self.root+'/a',self.root+'/b',4,-1))
        with self.assertRaises(PermissionError):self.check('open',())
        with self.assertRaises(PermissionError):
            check_event('open',(self.root+'/link','r',0),self.root,lambda _: '/outside')


if __name__=='__main__':unittest.main()
