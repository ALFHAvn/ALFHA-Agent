"""Offline exact-binding/grading tests; candidate and worker text are never invoked."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from evaluations import allocator_profile as profile
from evaluations import functional_harness as harness
from tests.test_functional_worker import raw_output


class AllocatorProfileTests(unittest.TestCase):
    def setUp(self):
        # Exact reviewed output retained as text data, not an executable reference solution.
        baseline=(Path(__file__).resolve().parent.parent/'pilots/capacity_allocator/allocator.py').read_text()
        self.source=baseline.replace('    raise NotImplementedError()',
            '    for capacity in capacities:\n        if remaining <= 0:\n'
            '            allocations.append(0)\n            continue\n'
            '        allocation = min(remaining, capacity)\n        allocations.append(allocation)\n'
            '        remaining -= allocation')
        self.request=profile.make_request({'allocator.py':self.source})

    def frames(self):
        frames=[{'kind':'start','version':1,'request_id':self.request['request_id'],'task_id':profile.TASK_ID}]
        for i,v in enumerate(profile.vectors()):
            frames.extend([{'kind':'vector_start','index':i},
                {'kind':'vector_result','index':i,'status':'returned',
                 'calls':[{'value':copy.deepcopy(v['expected']),'args_after':copy.deepcopy(v['args'])} for _ in range(2)],
                 'new_dict':True,'new_allocations':True,'error':None}])
        return frames+[{'kind':'end','count':12}]

    def grade(self, frames=None, **metadata):
        return profile._grade_observations(self.request,{**raw_output(self.frames() if frames is None else frames),**metadata})

    def test_exact_binding_and_input_only_protocol(self):
        self.assertEqual(hashlib.sha256(self.source.encode()).hexdigest(),profile.SOURCE_HASH)
        self.assertEqual(len(self.request['vectors']),12)
        self.assertTrue(all(set(v)=={'args'} for v in self.request['vectors']))
        self.assertFalse(profile.EXECUTION_ENABLED)
        self.assertFalse(profile.execute()['candidate_executed'])
        self.assertFalse(hasattr(profile,'run'))

    def test_unauthorized_paths_extra_files_and_source_bytes_rejected(self):
        for files in ({},{'../allocator.py':self.source},{'allocator.py':self.source,'README.md':''},
                      {'allocator.py':self.source+'\n'},{'allocator.py':self.source.encode()}):
            with self.subTest(files=list(files)),self.assertRaises(ValueError):profile.make_request(files)

    def test_hash_and_policy_mismatches_fail_closed(self):
        with patch.object(profile,'ACCEPTANCE_HASH','0'*64),self.assertRaises(ValueError):
            profile.make_request({'allocator.py':self.source})
        with patch.object(harness.policy,'validate_source',return_value={'static_policy_passed':False,'diagnostics':['denied']}):
            with self.assertRaisesRegex(ValueError,'policy rejected'):profile.make_request({'allocator.py':self.source})
            with self.assertRaisesRegex(ValueError,'policy rejected'):profile.worker_program(self.request)

    def test_incomplete_or_changed_request_rejected(self):
        for key,value in [('source','def x(): pass'),('vectors',[]),('parameters',['records']),
                ('version',True),('function','other'),('task_id','sum_even'),('request_id','wrong')]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                profile.worker_program({**self.request,key:value})
        altered=copy.deepcopy(self.request);altered['vectors'][0]['args'][1]=False
        with self.assertRaises(ValueError):profile.worker_program(altered)
        with self.assertRaises(ValueError):profile.worker_program({**self.request,'expected':'forged'})
        with self.assertRaises(ValueError):profile.worker_program({k:v for k,v in self.request.items() if k!='source'})

    def test_generic_registry_and_all_defaults_remain_closed(self):
        with self.assertRaises(ValueError):harness.make_request(profile.TASK_ID,self.source)
        job=profile.make_job({'allocator.py':self.source})
        profile.validate_job(job)
        self.assertFalse(job['execution_authorized'])
        self.assertFalse(profile.execute(job,approved=True)['candidate_executed'])
        self.assertFalse(profile.grade(job,raw_output(self.frames()),{}, {})['passed'])

    def test_job_tampering_rejected(self):
        job=profile.make_job({'allocator.py':self.source})
        for key,value in [('image','python:latest'),('program','changed'),('profile_sha256','0'*64),
                          ('source_sha256','0'*64),('program_sha256','0'*64),('execution_authorized',True)]:
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_job({**job,key:value})
        with self.assertRaises(ValueError):profile.validate_job({k:v for k,v in job.items() if k!='request'})
        with patch.object(profile,'profile_hash',return_value='f'*64),self.assertRaises(ValueError):profile.validate_job(job)

    def test_program_text_is_bounded_input_only_and_not_executed(self):
        program=profile.worker_program(self.request)
        ast.parse(program)  # Text inspection only, never compile/exec the worker or candidate.
        self.assertLess(len(program.encode()),100000)
        self.assertNotIn("'expected':",program)
        self.assertNotIn('capacity_allocator/acceptance.json',program)
        self.assertIn('references[0] is not references[1]',program)
        self.assertIn("references[0]['allocations'] is not references[1]['allocations']",program)
        self.assertIn('Restricted Docker worker required',program)
        self.assertIn("if row['status']=='runtime_error':",program)
        self.assertIn('No further candidate calls',program)

    def test_program_stable_across_process_hash_seeds(self):
        request={**self.request,'request_id':'0'*32}
        script=('import json,hashlib; from evaluations import allocator_profile as p; '
                'r=json.loads('+repr(json.dumps(request))+'); '
                'print(hashlib.sha256(p.worker_program(r).encode()).hexdigest())')
        outputs=[subprocess.check_output([sys.executable,'-B','-c',script],
            cwd=Path(__file__).resolve().parent.parent,env={**os.environ,'PYTHONHASHSEED':seed},
            text=True,timeout=20).strip() for seed in ('1','23')]
        self.assertEqual(outputs[0],outputs[1])
        self.assertEqual(outputs[0],hashlib.sha256(profile.worker_program(request).encode()).hexdigest())

    def test_synthetic_correct_pairs_grade_twentyfour_calls(self):
        result=self.grade()
        self.assertTrue(result['passed']);self.assertEqual(result['passed_count'],12)
        self.assertEqual(result['calls_completed'],24);self.assertEqual(result['unexecuted'],0)
        self.assertEqual(len(result['results'][0]['calls']),2)

    def test_wrong_values_input_mutation_or_reused_results_fail(self):
        for kind in ('dict','list','value','bool','input','extra_key','second_call'):
            frames=self.frames();row=frames[2]
            if kind=='dict':row['new_dict']=False
            if kind=='list':row['new_allocations']=False
            if kind=='value':row['calls'][0]['value']['remaining']=9
            if kind=='bool':row['calls'][0]['value']['remaining']=False
            if kind=='input':row['calls'][0]['args_after'][0].append(1)
            if kind=='extra_key':row['calls'][0]['value']['extra']=1
            if kind=='second_call':row['calls'][1]['value']['remaining']=8
            with self.subTest(kind=kind):
                result=self.grade(frames);self.assertFalse(result['passed']);self.assertEqual(result['passed_count'],11)

    def test_incomplete_forged_out_of_order_frames_rejected(self):
        for kind in ('missing','extra','int_identity','duplicate','header','order','end','calls','args','pass'):
            frames=self.frames();row=frames[2]
            if kind=='missing':del row['new_allocations']
            if kind=='extra':row['unknown']=True
            if kind=='int_identity':row['new_dict']=1
            if kind=='duplicate':frames.insert(3,copy.deepcopy(row))
            if kind=='header':frames[0]['request_id']='0'*32
            if kind=='order':frames[1]['index']=True
            if kind=='end':frames[-1]['count']=11
            if kind=='calls':row['calls'].pop()
            if kind=='args':row['calls'][0]['args_after']=[]
            if kind=='pass':row['calls'][0]['passed']=True
            with self.subTest(kind=kind):self.assertEqual(self.grade(frames)['status'],'malformed_result')
        for text in ('not json\n','{}','{}\n'+'x'*65536,'{"kind":"start","kind":"end"}\n'):
            self.assertEqual(self.grade(stdout=text)['status'],'malformed_result')
        self.assertEqual(self.grade(self.frames()[:-3]+[{'kind':'end','count':11}])['status'],'malformed_result')

    def test_runtime_failure_stops_and_preserves_unexecuted_counts(self):
        for first_completed in (False,True):
            frames=self.frames()[:3];row=frames[2]
            row.update(status='runtime_error',calls=row['calls'][:1] if first_completed else [],
                       new_dict=False,new_allocations=False,error='RuntimeError: fixture')
            frames.append({'kind':'end','count':1})
            result=self.grade(frames)
            self.assertEqual(result['status'],'runtime_error');self.assertEqual(result['executed'],1)
            self.assertEqual(result['unexecuted'],11);self.assertIsNone(result['score'])
            self.assertEqual(result['calls_completed'],int(first_completed))

    def test_public_grader_requires_evidence_and_reuses_strict_verifier(self):
        job=profile.make_job({'allocator.py':self.source});self.request=job['request']
        with patch.object(profile.transport_checks,'_transport_evidence') as evidence:
            self.assertTrue(profile.grade(job,raw_output(self.frames()),{}, {})['passed'])
            evidence.assert_called_once()
        with patch.object(profile.transport_checks,'_transport_evidence',side_effect=ValueError('mismatch')):
            self.assertEqual(profile.grade(job,raw_output(self.frames()),{}, {})['failure_domain'],'runtime_verification')

    def test_real_verifier_with_synthetic_inspection_rejects_each_evidence_failure(self):
        from tests.test_task_manager_profile import verification
        from tests.test_docker_transport import FakeDocker
        job=profile.make_job({'allocator.py':self.source});self.request=job['request']
        verified=verification();doc=FakeDocker().doc
        raw={**raw_output(self.frames()),'policy_verification':[],
             'identity':verified['identity'],'inspection':doc,'container_state':doc['State'],
             'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock_absent':True}}}
        self.assertTrue(profile.grade(job,raw,verified,verified)['passed'])
        for key,value in [('timed_out',True),('output_truncated',True),('io_incomplete',True),
                          ('exit_status',1),('stderr','unexpected'),('inspection',{}),
                          ('identity',{}),('container_state',{}),('policy_verification',['bad']),
                          ('cleanup',{'status':'removed','verified_absent':True})]:
            with self.subTest(key=key):
                result=profile.grade(job,{**raw,key:value},verified,verified)
                self.assertFalse(result['passed']);self.assertEqual(result['failure_domain'],'runtime_verification')
        after=copy.deepcopy(verified);after['identity']['image_id']='changed'
        self.assertFalse(profile.grade(job,raw,verified,after)['passed'])
        self.assertNotIn('evaluations.allocator_worker',sys.modules)

    def test_transport_and_cleanup_failures_never_pass(self):
        job=profile.make_job({'allocator.py':self.source});self.request=job['request']
        for metadata in ({'cleanup':{'verified_absent':False}},{'timed_out':True},{'exit_status':1},
                         {'stderr':'unexpected'},{'output_truncated':True},{'io_incomplete':True}):
            with self.subTest(metadata=metadata):
                self.assertFalse(profile.grade(job,{**raw_output(self.frames()),**metadata},{},{})['passed'])
                self.assertFalse(self.grade(**metadata)['passed'])


if __name__=='__main__':unittest.main()
