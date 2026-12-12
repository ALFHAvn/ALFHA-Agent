"""Synthetic result frames and trusted source strings; never execute candidates."""
import ast
import base64
import copy
import hashlib
import json
import unittest
from unittest.mock import patch
from evaluations import task_manager_search_profile as profile
from tests.test_task_manager_pending_profile import pending_files
from tests.test_task_manager_profile import verification
from tests.test_docker_transport import FakeDocker


def assisted_files():
    files=pending_files()
    changes={
        "    list_parser.add_argument('--pending', action='store_true')\n":
        "    list_parser.add_argument('--pending', action='store_true')\n    list_parser.add_argument('--search', type=str, default='')\n",
        "        elif args.command == 'list':\n":
        "        elif args.command == 'list':\n            search_query = args.search.lower()\n",
        "                    continue\n                marker =":
        "                    continue\n                if search_query and task['title'].lower().find(search_query) == -1:\n                    continue\n                marker ="}
    for old,new in changes.items():
        assert files['main.py'].count(old)==1
        files['main.py']=files['main.py'].replace(old,new)
    return files


def frame(job):
    case=next(c for c in profile.cases() if c['id']==job['request']['case_id'])
    added=case['oracle']=='add_consistent_uuid';identifier='a'*32
    if added:
        state=copy.deepcopy(case['expected_existing_tasks'])+[{'id':identifier,**case['expected_appended_fields']}]
        data=profile.storage_profile._encoded(state)
    else:
        data=(None if case['initial_storage_utf8'] is None else case['initial_storage_utf8'].encode()) if case['require_unchanged_bytes'] else profile.storage_profile._encoded(case['expected_final_json'])
    rows=[{'return_code':call['expected_return_code'],'stdout':'Added: '+identifier+'\n' if added else call['expected_stdout'],
           'stderr':call['expected_stderr'],'error':None,'exists':data is not None,
           'data_b64':None if data is None else base64.b64encode(data).decode()} for call in case['calls']]
    return {'version':1,**{k:job['request'][k] for k in ('profile','request_id','case_id','source_hashes')},
            'observations':rows,'entries':[] if data is None else ['tasks.json']}


def raw(job):
    doc=FakeDocker().doc
    return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
            'io_incomplete':False,'stderr':'','stdout':json.dumps(frame(job)),
            'identity':verification()['identity'],'inspection':doc,'container_state':doc['State'],
            'policy_verification':[],'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock':True}}}


class SearchProfileTests(unittest.TestCase):
    def setUp(self):
        self.files=assisted_files();self.job=profile.build_job(self.files,'search:mixed_case_title_only');self.v=verification()

    def grade(self, document=None, job=None, after=None):
        selected=self.job if job is None else job
        return profile.grade(selected,raw(self.job) if document is None else document,
                             self.v,self.v if after is None else after)

    def mutate(self, mutation, case_id='search:mixed_case_title_only'):
        job=profile.build_job(self.files,case_id);value=raw(job);body=json.loads(value['stdout']);mutation(body)
        value['stdout']=json.dumps(body);return self.grade(value,job)

    def test_all_seventeen_jobs_eighteen_calls_grade_synthetic_observations(self):
        cases=profile.cases();self.assertEqual(len(cases),17);self.assertEqual(sum(len(c['calls']) for c in cases),18)
        self.assertEqual(len({c['id'] for c in cases}),17)
        for case in cases:
            job=profile.build_job(self.files,case['id']);self.assertEqual(profile.validate_job(job),case)
            result=self.grade(raw(job),job=job);self.assertTrue(result['passed'],result)
        ast.parse(self.job['program'])

    def test_exact_hashes_immutable_scope_and_original_model_outputs_rejected(self):
        self.assertEqual(hashlib.sha256(self.files['main.py'].encode()).hexdigest(),profile.HASHES['main.py'])
        for name in self.files:
            files=dict(self.files);files[name]+='\n'
            with self.assertRaises(ValueError):profile.build_job(files,'search:no_match')
        for files in ({},{**self.files,'README.md':''},{'../main.py':self.files['main.py']}):
            with self.assertRaises(ValueError):profile.build_job(files,'search:no_match')
        bad=dict(self.files);bad['main.py']=bad['main.py'].replace("    commands =", "    parser.add_argument('--search', type=str, default='')\n    commands =",1)
        self.assertEqual(hashlib.sha256(bad['main.py'].encode()).hexdigest(),'1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4')
        with self.assertRaises(ValueError):profile.build_job(bad,'search:no_match')
        with self.assertRaises(TypeError):profile.HASHES['main.py']='forged'
        for name in ('no_match','other','search:unknown'):
            with self.assertRaises(ValueError):profile.build_job(self.files,name)

    def test_worker_changes_only_identity_literals_and_has_input_only_cases(self):
        text=profile.reference.worker_text().replace(profile.REFERENCE_MAIN_SHA256,profile.HASHES['main.py'],1).replace(profile.reference.PROFILE,profile.PROFILE,1)
        self.assertEqual(text,profile.worker_text())
        self.assertNotIn('expected_stdout',self.job['program'])
        self.assertNotIn('stdout_pattern',self.job['program'])
        self.assertNotIn('^Added:',self.job['program'])
        self.assertNotIn('expected_existing_tasks',self.job['program'])
        self.assertEqual(set(profile.fixed_cli_inputs()),{c['id'] for c in profile.cases()})
        self.assertTrue(all(set(v)=={'commands','fixture_b64'} for v in profile.fixed_cli_inputs().values()))

    def test_reference_case_and_worker_drift_fail_closed(self):
        for name in ('REFERENCE_SHA256','CLI_SHA256','CASE_SHA256'):
            with patch.object(profile,name,'0'*64):
                with self.assertRaises(ValueError):profile.build_job(self.files,'search:no_match')
        with patch.object(profile.reference,'BASE_WORKER_SHA256','0'*64):
            with self.assertRaises(ValueError):profile.build_job(self.files,'search:no_match')

    def test_modified_request_program_and_execution_flags_rejected(self):
        for key,value in (('commands',[['list','--file','/host']]),('fixture_b64','e30='),
                          ('source_hashes',{}),('case_id','search:unknown'),('version',True),('profile','other'),('request_id','bad')):
            job=copy.deepcopy(self.job);job['request'][key]=value
            self.assertEqual(self.grade(job=job)['failure_domain'],'job_policy')
        for key,value in (('execution_authorized',True),('image','python:latest'),('profile_sha256','bad'),('base_worker_sha256','bad')):
            job=copy.deepcopy(self.job);job[key]=value
            self.assertEqual(self.grade(job=job)['failure_domain'],'job_policy')
        job=copy.deepcopy(self.job);job['program']+='\nprint("forged")';job['program_sha256']=hashlib.sha256(job['program'].encode()).hexdigest()
        self.assertEqual(self.grade(job=job)['failure_domain'],'job_policy')
        self.assertEqual(self.grade(job={})['failure_domain'],'job_policy')
        for key in self.job:
            job=copy.deepcopy(self.job);del job[key]
            self.assertEqual(self.grade(job=job)['failure_domain'],'job_policy')

    def test_uuid_output_and_persisted_identity_must_match(self):
        for value in ('Added: invalid\n','Added: '+'b'*32+'\n','Added: '+'a'*32+'\nextra', 'Added: '+'A'*32+'\n'):
            result=self.mutate(lambda f:f['observations'][0].update(stdout=value),'search:preserve_add')
            self.assertEqual(result['status'],'failed_assertion')

    def test_add_cannot_drop_reorder_modify_or_append_extra_data(self):
        def change(frame, mutate):
            row=frame['observations'][0];state=json.loads(base64.b64decode(row['data_b64']));mutate(state)
            row['data_b64']=base64.b64encode(json.dumps(state).encode()).decode()
        for mutate in (lambda s:s.pop(0),lambda s:s.reverse(),lambda s:s[0].update(title='changed'),
                       lambda s:s[-1].update(title='Other'),lambda s:s[-1].update(completed=0),
                       lambda s:s[-1].update(extra='unexpected'),lambda s:s.append(s[-1])):
            result=self.mutate(lambda f:change(f,mutate),'search:preserve_add')
            self.assertEqual(result['status'],'failed_assertion')

    def test_listing_bytes_and_output_remain_exact(self):
        for change in (lambda f:f['observations'][0].update(stdout='wrong'),
                       lambda f:f['observations'][0].update(data_b64=base64.b64encode(b'[]').decode()),
                       lambda f:f.update(entries=['tasks.json','.tasks-left.tmp'])):
            self.assertFalse(self.mutate(change)['passed'])
        result=self.mutate(lambda f:f['observations'][0].update(exists=True,data_b64='W10='),'search:absent_storage')
        self.assertFalse(result['passed'])

    def test_partial_forged_duplicate_and_malformed_frames_rejected(self):
        for body in ('{}','not json','{"version":1,"version":1}',raw(self.job)['stdout']+'{}'):
            value=raw(self.job);value['stdout']=body
            self.assertEqual(self.grade(value)['status'],'execution_error')
        for change in (lambda f:f.update(observations=[]),lambda f:f.update(passed=True),
                       lambda f:f.update(profile='other'),lambda f:f['observations'][0].update(return_code=True)):
            self.assertEqual(self.mutate(change)['status'],'execution_error')

    def test_runtime_error_is_separate_from_failed_assertion(self):
        self.assertEqual(self.mutate(lambda f:f['observations'][0].update(error='OSError'))['status'],'runtime_error')
        self.assertEqual(self.mutate(lambda f:f['observations'][0].update(stdout='wrong'))['status'],'failed_assertion')

    def test_timeout_cleanup_policy_and_missing_verification_fail_closed(self):
        for key,value in (('timed_out',True),('output_truncated',True),('io_incomplete',True),('stderr','bad'),
                          ('cleanup',{}),('policy_verification',['bad'])):
            result=raw(self.job);result[key]=value
            self.assertEqual(self.grade(result)['failure_domain'],'runtime_verification')
        after=copy.deepcopy(self.v);del after['current_verification']
        self.assertEqual(self.grade(after=after)['failure_domain'],'runtime_verification')
        self.assertEqual(self.grade(after={})['failure_domain'],'runtime_verification')
        result=raw(self.job);result['inspection']['HostConfig']['NetworkMode']='bridge'
        self.assertEqual(self.grade(result)['failure_domain'],'runtime_verification')

    def test_default_execute_never_starts_a_process(self):
        with patch('subprocess.Popen',side_effect=AssertionError('No processes')):
            self.assertEqual(profile.execute(self.job)['status'],'blocked')
            self.assertFalse(profile.execute(self.job)['candidate_executed'])

    def test_general_worker_and_pure_source_policy_are_not_expanded(self):
        from evaluations import functional_harness as harness
        checks=harness.policy.validate_source(self.files['main.py'],{'function':'main','parameters':['argv']})
        self.assertFalse(checks['static_policy_passed'])
        with self.assertRaises(ValueError):harness.make_request(profile.PROFILE,self.files['main.py'])


if __name__=='__main__':unittest.main()
