"""Exact candidate strings and synthetic observations only; no candidate execution."""
import ast
import base64
import copy
import hashlib
import inspect
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluations import task_manager_coder_storage_profile as profile
from evaluations import task_manager_profile as reference
from evaluations.task_manager_filesystem import check_event
from tests.test_task_manager_profile import raw as reference_raw, verification


def candidate_files():
    # Non-executable fixture string for the already reviewed exact output.
    source=(Path(__file__).parent.parent/'pilots/task_manager/storage.py').read_text(encoding='utf-8')
    old="    raise NotImplementedError('Task completion is not implemented')"
    body="""    tasks = load_tasks(path)
    try:
        for task in tasks:
            if task['id'] == task_id:
                task['completed'] = True
                save_tasks(path, tasks)
                return True
    except ValueError as exc:
        return False
    return False"""
    assert source.count(old)==1
    return {'storage.py':source.replace(old,body)}


def raw(job):
    value=reference_raw(job)  # Synthetic host fixture, never candidate observations.
    frame=json.loads(value['stdout'])
    frame['profile']=job['request']['profile']
    value['stdout']=json.dumps(frame)
    return value


class CoderStorageProfileTests(unittest.TestCase):
    def setUp(self):
        self.files=candidate_files()
        self.job=profile.build_job(self.files,'complete')
        self.v=verification()

    def grade(self, job=None, result=None, after=None):
        return profile.grade(job or self.job, result or raw(self.job), self.v, after or self.v)

    def test_all_fixed_case_synthetic_grades_and_no_execution(self):
        self.assertEqual(len(profile.cases()),9)
        self.assertEqual(sum(len(row['ids']) for row in profile.cases()),11)
        for row in profile.cases():
            job=profile.build_job(self.files,row['id'])
            self.assertFalse(job['execution_authorized'])
            self.assertEqual(profile.grade(job,raw(job),self.v,self.v)['status'],'passed')
        with patch('subprocess.Popen',side_effect=AssertionError('No native processes')):
            self.assertEqual(profile.execute(self.job)['status'],'blocked')
            self.assertFalse(profile.execute(self.job)['candidate_executed'])

    def test_exact_source_scope_and_immutable_hashes(self):
        self.assertEqual(hashlib.sha256(self.files['storage.py'].encode()).hexdigest(),profile.HASHES['storage.py'])
        for files in ({},{'storage.py':self.files['storage.py']+'\n'},
                      {'storage.py':reference.HASHES['storage.py']},
                      {'../storage.py':self.files['storage.py']},
                      {**self.files,'main.py':'extra'}, {**self.files,'docker.sock':''}):
            with self.assertRaises(ValueError):profile.build_job(files,'complete')
        with self.assertRaises(TypeError):profile.HASHES['storage.py']='changed'
        with self.assertRaises(ValueError):profile.build_job(self.files,'other')

    def test_reference_and_worker_remain_pinned_and_grader_rules_identical(self):
        self.assertEqual(hashlib.sha256(Path(reference.__file__).read_bytes()).hexdigest(),profile.REFERENCE_SHA256)
        self.assertEqual(hashlib.sha256(profile.WORKER.read_bytes()).hexdigest(),profile.WORKER_SHA256)
        self.assertEqual(ast.dump(ast.parse(inspect.getsource(profile.grade))),
                         ast.dump(ast.parse(inspect.getsource(reference.grade))))
        expected=profile.WORKER.read_text().replace(reference.PROFILE,profile.PROFILE).replace(
            profile.REFERENCE_SOURCE_SHA256,profile.HASHES['storage.py'])
        self.assertEqual(profile.worker_text(),expected)
        self.assertNotIn("'expected'",self.job['request'])
        self.assertNotIn('expected',self.job['request'])
        with patch.object(profile,'WORKER_SHA256','0'*64):
            with self.assertRaises(ValueError):profile.build_job(self.files,'complete')
        with patch.object(profile,'CASE_SHA256','0'*64):
            with self.assertRaises(ValueError):profile.cases()
        with patch.object(reference,'cases',return_value=[]):
            with self.assertRaises(ValueError):profile.cases()

    def test_altered_request_program_and_authorization_rejected(self):
        mutations=[('request',key,value) for key,value in (
            ('source',self.files['storage.py']+'\n'),('source_sha256','0'*64),('profile',reference.PROFILE),
            ('ids',['outside']),('fixture_b64','e30='),('request_id','bad'),('version',True),('case_id','unknown'))]
        mutations += [('job',key,value) for key,value in (
            ('image','python:latest'),('profile_sha256','bad'),('execution_authorized',True))]
        for location,key,value in mutations:
            job=copy.deepcopy(self.job)
            (job['request'] if location=='request' else job)[key]=value
            self.assertEqual(self.grade(job=job)['status'],'execution_error')
        job=copy.deepcopy(self.job);job['program']+='\nprint("spoof")'
        job['program_sha256']=hashlib.sha256(job['program'].encode()).hexdigest()
        self.assertEqual(self.grade(job=job)['status'],'execution_error')
        for key in self.job:
            job=copy.deepcopy(self.job);del job[key]
            self.assertEqual(self.grade(job=job)['status'],'execution_error')

    def test_missing_and_mismatched_isolation_fails_closed(self):
        for mutate in (lambda v:v.pop('verified'),lambda v:v['security_checks'].clear(),
                       lambda v:v.pop('current_verification'),
                       lambda v:v['identity']['policy'].update(network='bridge')):
            after=copy.deepcopy(self.v);mutate(after)
            self.assertEqual(self.grade(after=after)['status'],'execution_error')

    def test_transport_timeout_output_cleanup_and_inspection_rejected(self):
        for key,value in (('timed_out',True),('output_truncated',True),('io_incomplete',True),
                          ('stderr','unexpected'),('cleanup',{}),('policy_verification',['bad'])):
            result=raw(self.job);result[key]=value
            self.assertEqual(self.grade(result=result)['status'],'execution_error')
        result=raw(self.job);result['inspection']['HostConfig']['NetworkMode']='bridge'
        self.assertEqual(self.grade(result=result)['status'],'execution_error')

    def test_forged_malformed_and_extra_output_not_trusted(self):
        for stdout in ('not json','{}',raw(self.job)['stdout']+'\n{}',
                       '{"version":1,"version":1}', '{"passed":true}'):
            result=raw(self.job);result['stdout']=stdout
            self.assertEqual(self.grade(result=result)['status'],'execution_error')
        for key,value in (('observations',[]),('profile','forged'),('entries',['../outside'])):
            result=raw(self.job);frame=json.loads(result['stdout']);frame[key]=value
            result['stdout']=json.dumps(frame)
            self.assertEqual(self.grade(result=result)['status'],'execution_error')

    def test_wrong_state_runtime_error_and_failed_assertions_distinct(self):
        result=raw(self.job);frame=json.loads(result['stdout'])
        frame['observations'][0]['data_b64']=base64.b64encode(b'[]').decode()
        result['stdout']=json.dumps(frame)
        self.assertEqual(self.grade(result=result)['status'],'failed_assertion')
        frame['observations'][0]['error']='OSError'
        result['stdout']=json.dumps(frame)
        self.assertEqual(self.grade(result=result)['status'],'runtime_error')

    def test_existing_filesystem_audit_rejects_escapes_and_processes(self):
        import posixpath
        for event,args in (('open',('/etc/passwd','r',0)),('open',('/tmp/job/../other','w',0)),
                           ('os.rename',('/tmp/job/tasks.json','/tmp/other',-1,-1)),
                           ('socket.connect',()),('subprocess.Popen',())):
            with self.assertRaises(PermissionError):check_event(event,args,'/tmp/job',posixpath.normpath)


if __name__=='__main__':unittest.main()
