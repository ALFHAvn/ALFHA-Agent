"""Synthetic frames and source strings only; never execute candidate/worker code."""
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from evaluations import task_manager_rename_profile as profile
from tests.test_task_manager_profile import verification
from tests.test_docker_transport import FakeDocker


def files():
    fixture=Path(__file__).resolve().parent.parent/'pilots/task_manager/rename'
    source=(fixture/'storage.py').read_text()
    replacement="            if task['title'] == title:\n                return True\n\n            task['title'] = title\n\n            save_tasks(path, tasks)\n\n            return True"
    return {'storage.py':source.replace('            raise NotImplementedError()',replacement),
            'main.py':(fixture/'main.py').read_text()}


def frame(job):
    case=profile.validate_job(job);req=job['request']
    common={'version':1,**{k:req[k] for k in ('profile','request_id','case_id','source_hashes')}}
    if case['kind']=='cli':
        state=(None if case['initial_storage_utf8'] is None else case['initial_storage_utf8'].encode()) if case['require_unchanged_bytes'] else profile.storage_profile._encoded(case['expected_final_json'])
        rows=[{'return_code':c['expected_return_code'],'stdout':c['expected_stdout'],
               'stderr':c['expected_stderr'],'error':None,'exists':state is not None,
               'data_b64':None if state is None else base64.b64encode(state).decode()} for c in case['calls']]
        return {**common,'observations':rows,'entries':['tasks.json'] if state is not None else []}
    saved=copy.deepcopy(case['initial_json'])
    next(t for t in saved if t['id']==case['task_id'])['title']=case['new_title'].strip()
    return {**common,'entries':['tasks.json'],'observation':{'returned':None,
        'exception_type':'OSError','exception_message':'controlled save failure','same_failure':True,
        'save_calls':[{'target_matches':True,'tasks':saved}],'exists':True,
        'data_b64':job['request']['fixture_b64']}}


def raw(job):
    doc=FakeDocker().doc
    return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
        'io_incomplete':False,'stderr':'','stdout':json.dumps(frame(job)),
        'identity':verification()['identity'],'inspection':doc,'container_state':doc['State'],
        'policy_verification':[],'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock':True}}}


class RenameProfileTests(unittest.TestCase):
    def setUp(self):
        self.files=files();self.job=profile.build_job(self.files,'rename_first');self.v=verification()

    def grade(self,body=None,job=None,document=None,after=None):
        job=self.job if job is None else job
        value=raw(job) if document is None else document
        if body is not None:value['stdout']=json.dumps(body)
        return profile.grade(job,value,self.v,self.v if after is None else after)

    def test_exact_scope_disabled_and_eleven_synthetic_cases(self):
        cases=profile.cases();self.assertEqual(len(cases),11)
        self.assertEqual(sum(len(c['calls']) for c in cases if c['kind']=='cli'),11)
        self.assertFalse(profile.EXECUTION_ENABLED)
        for case in cases:
            job=profile.build_job(self.files,case['id'])
            self.assertTrue(self.grade(job=job)['passed'],case['id'])
            self.assertFalse(job['execution_authorized'])
        with patch('subprocess.Popen',side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job,authorized=True)['status'],'blocked')
        self.assertNotIn('evaluations.task_manager_rename_fault_worker',sys.modules)
        self.assertNotIn('evaluations.task_manager_cli_worker',sys.modules)

    def test_hashes_paths_extra_files_and_case_ids_fail_closed(self):
        for name in self.files:
            changed=dict(self.files);changed[name]+='\n'
            with self.assertRaises(ValueError):profile.build_job(changed,'rename_first')
        for name in ('../storage.py','test_storage.py','docker.sock'):
            with self.assertRaises(ValueError):profile.build_job({**self.files,name:''},'rename_first')
        for values in ({},{'storage.py':self.files['storage.py']},{**self.files,'main.py':b'bytes'}):
            with self.assertRaises(ValueError):profile.build_job(values,'rename_first')
        with self.assertRaises(ValueError):profile.build_job(self.files,'unknown')

    def test_manifest_dependencies_and_worker_literal_guards(self):
        with patch.object(profile,'CASE_HASH','0'*64),self.assertRaises(ValueError):profile.cases()
        with patch.object(profile,'DEPENDENCIES',{'task_manager_cli_worker.py':'0'*64}),self.assertRaises(ValueError):profile.worker_text('cli')
        original=profile.CLI_WORKER.read_bytes()
        for replacement in (original.replace(b'reviewed-task-manager-cli-v1',b'other'),
                            original+b'\n# reviewed-task-manager-cli-v1'):
            with patch.object(Path,'read_bytes',return_value=replacement),patch.object(profile,'_binding',return_value={}):
                with self.assertRaisesRegex(ValueError,'literal'):profile.worker_text('cli')
        with self.assertRaises(ValueError):profile.worker_text('other')

    def test_incomplete_jobs_and_changed_requests_cannot_construct_authority(self):
        for key,value in [('version',True),('request_id','bad'),('case_id','unknown'),('commands',[]),
                          ('fixture_b64',None),('source_hashes',{})]:
            job=copy.deepcopy(self.job);job['request'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_job(job)
        for key,value in [('image','python:latest'),('execution_authorized',True),('profile_sha256','0'*64),
                          ('program','changed'),('program_sha256','0'*64)]:
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_job({**self.job,key:value})
        with self.assertRaises(ValueError):profile.validate_job({k:v for k,v in self.job.items() if k!='program'})
        with self.assertRaises(ValueError):profile.validate_job({**self.job,'approved':True})

    def test_programs_are_text_only_bounded_and_input_only(self):
        for name in ('rename_first','save_error_propagates'):
            job=profile.build_job(self.files,name);program=job['program'];ast.parse(program)
            self.assertLess(len(program.encode()),100000)
            self.assertNotIn('expected_final_json',program);self.assertNotIn('expected_exception_type',program)
            self.assertNotIn(str(Path.cwd()),program)
            self.assertIn('Restricted Linux container required',program)
            self.assertIn('check_event(event,args,root,os.path.realpath)',program)
        program=profile.build_job(self.files,'save_error_propagates')['program']
        self.assertIn("namespace['save_tasks']=original",program)
        self.assertIn('raise failure',program)
        self.assertIn("namespace['rename_task'](target,command[1],command[2])",program)

    def test_program_identity_stable_across_hash_seeds(self):
        for name in ('rename_first','save_error_propagates'):
            job=profile.build_job(self.files,name);request=job['request'];request['request_id']='0'*32
            script=('import json,hashlib; from evaluations import task_manager_rename_profile as p; '
                    'r=json.loads('+repr(json.dumps(request))+'); '
                    'print(hashlib.sha256(p._program(r).encode()).hexdigest())')
            outputs=[subprocess.check_output([sys.executable,'-B','-c',script],text=True,timeout=20,
                cwd=Path(__file__).resolve().parent.parent,env={**os.environ,'PYTHONHASHSEED':seed}).strip() for seed in ('1','23')]
            self.assertEqual(outputs[0],outputs[1])
            self.assertEqual(outputs[0],hashlib.sha256(profile._program(request).encode()).hexdigest())

    def test_wrong_return_output_or_missing_persistence_fail(self):
        for kind in ('return','bool','stdout','stderr','missing_save','metadata','nested','order','id','extra_task','title','tempfile'):
            body=frame(self.job);row=body['observations'][0]
            if kind=='return':row['return_code']=1
            if kind=='bool':row['return_code']=False
            if kind=='stdout':row['stdout']='wrong\n'
            if kind=='stderr':row['stderr']='wrong'
            if kind=='missing_save':row['data_b64']=self.job['request']['fixture_b64']
            if kind in ('metadata','nested','order','id','extra_task','title'):
                state=json.loads(base64.b64decode(row['data_b64']))
                if kind=='metadata':state[1]['completed']=False
                if kind=='nested':state[0]['metadata']['labels'].append('wrong')
                if kind=='order':state.reverse()
                if kind=='id':state[0]['id']='changed'
                if kind=='extra_task':state.append(copy.deepcopy(state[0]))
                if kind=='title':state[0]['title']='Wrong'
                row['data_b64']=base64.b64encode(json.dumps(state).encode()).decode()
            if kind=='tempfile':body['entries'].append('.tasks-leftover.tmp')
            with self.subTest(kind=kind):self.assertFalse(self.grade(body)['passed'])

    def test_noop_must_preserve_original_noncanonical_bytes(self):
        job=profile.build_job(self.files,'same_title');body=frame(job)
        state=json.loads(base64.b64decode(body['observations'][0]['data_b64']))
        body['observations'][0]['data_b64']=base64.b64encode(profile.storage_profile._encoded(state)).decode()
        self.assertFalse(self.grade(body,job)['passed'])
        job=profile.build_job(self.files,'missing_file');body=frame(job)
        body['observations'][0].update(exists=True,data_b64=base64.b64encode(b'[]').decode())
        body['entries']=['tasks.json'];self.assertFalse(self.grade(body,job)['passed'])

    def test_repeated_second_call_is_independently_graded(self):
        job=profile.build_job(self.files,'repeat');body=frame(job)
        body['observations'][1]['return_code']=1
        result=self.grade(body,job);self.assertFalse(result['passed'])
        self.assertTrue(result['calls'][0]['passed']);self.assertFalse(result['calls'][1]['passed'])

    def test_fault_requires_real_propagation_one_save_and_unchanged_disk(self):
        job=profile.build_job(self.files,'save_error_propagates')
        for kind in ('swallow','return','wrong_type','wrong_message','no_save','twice','wrong_path','wrong_payload','disk_write','identity'):
            body=frame(job);row=body['observation']
            if kind=='swallow':row.update(exception_type=None,exception_message=None,same_failure=False)
            if kind=='return':row['returned']=True
            if kind=='wrong_type':row['exception_type']='ValueError'
            if kind=='wrong_message':row['exception_message']='different'
            if kind=='no_save':row['save_calls']=[]
            if kind=='twice':row['save_calls']*=2
            if kind=='wrong_path':row['save_calls'][0]['target_matches']=False
            if kind=='wrong_payload':row['save_calls'][0]['tasks'][1]['completed']=False
            if kind=='disk_write':row['data_b64']=base64.b64encode(b'[]').decode()
            if kind=='identity':row['same_failure']=False
            with self.subTest(kind=kind):
                result=self.grade(body,job);self.assertFalse(result['passed'])
                self.assertEqual(result['status'],'runtime_error' if kind in ('wrong_type','wrong_message') else 'failed_assertion')

    def test_forged_malformed_or_incomplete_observations_fail(self):
        for kind in ('header','missing_row','extra_row','forged','bad_base64','identity','inventory','row_extra'):
            body=frame(self.job)
            if kind=='header':body['request_id']='f'*32
            if kind=='missing_row':body['observations']=[]
            if kind=='extra_row':body['observations']*=2
            if kind=='forged':body['passed']=True
            if kind=='bad_base64':body['observations'][0]['data_b64']='***'
            if kind=='identity':body['version']=True
            if kind=='inventory':body['entries']='tasks.json'
            if kind=='row_extra':body['observations'][0]['passed']=True
            with self.subTest(kind=kind):self.assertFalse(self.grade(body)['passed'])
        for text in ('not JSON','{"version":1,"version":1}','{}\nextra', 'x'*65537):
            value=raw(self.job);value['stdout']=text;self.assertFalse(self.grade(document=value)['passed'])
        job=profile.build_job(self.files,'save_error_propagates');body=frame(job)
        body['observation']['same_failure']=1
        self.assertFalse(self.grade(body,job)['passed'])

    def test_transport_verification_timeouts_and_cleanup_fail_closed(self):
        for key,value in [('timed_out',True),('exit_status',1),('stderr','unexpected'),('output_truncated',True),
                          ('io_incomplete',True),('inspection',{}),('container_state',{}),('identity',{}),
                          ('cleanup',{'verified_absent':True,'status':'removed'}),('policy_verification',['bad'])]:
            doc=raw(self.job);doc[key]=value
            with self.subTest(key=key):
                result=self.grade(document=doc);self.assertFalse(result['passed'])
                self.assertEqual(result['failure_domain'],'runtime_verification')
        after=copy.deepcopy(self.v);after['identity']['image_id']='changed'
        self.assertFalse(self.grade(after=after)['passed'])


if __name__=='__main__':unittest.main()
