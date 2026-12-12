"""Exact model source as inert text; trusted object fixtures and synthetic frames only."""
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
from evaluations import restock_profile as profile
from evaluations import restock_observer as observer
from tests.test_task_manager_profile import verification
from tests.test_docker_transport import FakeDocker


def source_text():
    return '''def plan_restock(items):
    """Return ordered shortages and their total unit cost without changing input."""
    shortages = []
    total_units = 0
    cost_cents = 0
    for item in items:
        shortage = max(item['target'] - item['stock'], 0)
        if shortage > 0:
            new_item = {'sku': item['sku'], 'units': shortage}
            shortages.append(new_item)
            total_units += shortage
            cost_cents += shortage * item['unit_cents']
    return {'shortages': shortages, 'total_units': total_units, 'cost_cents': cost_cents}
'''


class RestockObserverTests(unittest.TestCase):
    def test_fresh_empty_and_populated_handbuilt_outputs(self):
        args=[[{'sku':'x','stock':0,'target':1,'unit_cents':2,'extra':{'list':[]}}]]
        before=copy.deepcopy(args); retained=observer.input_containers(args)
        for rows in ([],[{'sku':'x','units':1}]):
            value={'shortages':rows,'total_units':len(rows),'cost_cents':2*len(rows)}
            result=observer.observe_restock(value,retained)
            self.assertIs(result['result'],value);self.assertIs(result['fresh'],True)
        self.assertEqual(args,before)
        self.assertTrue(any(obj is args[0][0]['extra']['list'] for obj in retained))

    def test_input_output_and_repeated_record_aliases_fail(self):
        record={'sku':'x','units':1};args=[[{'extra':{'record':record}}]]
        retained=observer.input_containers(args)
        self.assertFalse(observer.observe_restock({'shortages':[record],'total_units':1,'cost_cents':0},retained)['fresh'])
        fresh={'sku':'x','units':1}
        self.assertFalse(observer.observe_restock({'shortages':[fresh,fresh],'total_units':2,'cost_cents':0},retained)['fresh'])
        value={'shortages':[],'total_units':0,'cost_cents':0}
        self.assertFalse(observer.observe_restock(value,observer.input_containers([value]))['fresh'])
        rows=[];value={'shortages':rows,'total_units':0,'cost_cents':0}
        self.assertFalse(observer.observe_restock(value,observer.input_containers([rows]))['fresh'])

    def test_retention_survives_removing_original_input_references(self):
        record={'sku':'x','units':1}; args=[[record]]
        retained=observer.input_containers(args);args[0].clear()
        self.assertFalse(observer.observe_restock({'shortages':[record],'total_units':1,'cost_cents':0},retained)['fresh'])

    def test_invalid_shapes_and_bounded_observation(self):
        for value in (None,[],{}, {'shortages':{},'total_units':0,'cost_cents':0},
                      {'shortages':[{}],'total_units':0,'cost_cents':0},
                      {'shortages':[{'sku':'x','units':1,'extra':1}],'total_units':1,'cost_cents':0}):
            self.assertFalse(observer.observe_restock(value,[])['fresh'])
        for value in ([0]*4097,object()):
            with self.assertRaises(ValueError):observer.input_containers(value)
        value=[]
        for _ in range(18):value=[value]
        with self.assertRaises(ValueError):observer.input_containers(value)
        cycle=[];cycle.append(cycle)
        self.assertEqual(len(observer.input_containers(cycle)),1)


class RestockProfileTests(unittest.TestCase):
    def setUp(self):
        self.source=source_text();self.job=profile.make_job({'restock.py':self.source})
        self.request=self.job['request'];self.v=verification()

    def frames(self):
        frames=[{'kind':'start','version':1,'request_id':self.request['request_id'],'task_id':profile.TASK_ID}]
        for i,v in enumerate(profile.vectors()):
            frames.extend([{'kind':'vector_start','index':i},
                {'kind':'vector_result','index':i,'status':'returned',
                 'value':{'result':copy.deepcopy(v['expected']),'fresh':True},
                 'args_after':copy.deepcopy(v['args']),'new_list':False,'error':None}])
        return frames+[{'kind':'end','count':8}]

    def raw(self,frames=None):
        doc=FakeDocker().doc
        return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
            'io_incomplete':False,'stdout':'\n'.join(json.dumps(f) for f in (self.frames() if frames is None else frames))+'\n',
            'stderr':'','identity':self.v['identity'],'inspection':doc,'container_state':doc['State'],
            'policy_verification':[],'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock':True}}}

    def grade(self,frames=None,raw=None,job=None,after=None):
        return profile.grade(self.job if job is None else job,self.raw(frames) if raw is None else raw,
                             self.v,self.v if after is None else after)

    def test_synthetic_values_and_identity_pass_without_execution_authority(self):
        self.assertEqual(hashlib.sha256(self.source.encode()).hexdigest(),profile.SOURCE_HASH)
        self.assertEqual(len(self.request['vectors']),8)
        self.assertTrue(all(set(v)=={'args'} for v in self.request['vectors']))
        result=self.grade();self.assertTrue(result['passed']);self.assertEqual(result['passed_count'],8)
        self.assertTrue(all(row['result_fresh'] and row['result_identity_valid'] for row in result['results']))
        self.assertEqual(result['results'][4]['actual'],profile.vectors()[4]['expected'])
        self.assertFalse(profile.EXECUTION_ENABLED);self.assertFalse(self.job['execution_authorized'])
        with patch('subprocess.Popen',side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job,approved=True)['status'],'blocked')
        self.assertNotIn('evaluations.functional_worker',sys.modules)
        with self.assertRaises(ValueError):profile.harness.make_request(profile.TASK_ID,self.source)

    def test_hash_scope_manifest_dependencies_and_policy_fail_closed(self):
        for files in ({},{'../restock.py':self.source},{'restock.py':self.source,'README.md':''},
                      {'restock.py':self.source+'\n'},{'restock.py':self.source.encode()}):
            with self.assertRaises(ValueError):profile.make_request(files)
        with patch.object(profile,'ACCEPTANCE_HASH','0'*64),self.assertRaises(ValueError):profile.vectors()
        for name in profile.DEPENDENCIES:
            with patch.object(profile,'DEPENDENCIES',{name:'0'*64}),self.assertRaises(ValueError):profile.vectors()
        with patch.object(profile.harness.policy,'validate_source',return_value={'static_policy_passed':False,'diagnostics':['denied']}):
            with self.assertRaises(ValueError):profile.make_request({'restock.py':self.source})
            with self.assertRaises(ValueError):profile.validate_job(self.job)

    def test_incomplete_or_changed_request_and_job_fail_closed(self):
        for key,value in [('version',True),('source','changed'),('vectors',[]),('parameters',[]),
                          ('function','other'),('task_id','sum_even'),('request_id','bad')]:
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_request({**self.request,key:value})
        request=copy.deepcopy(self.request);request['vectors'][4]['args'][0][0]['target']=False
        with self.assertRaises(ValueError):profile.validate_request(request)
        for key in self.request:
            with self.assertRaises(ValueError):profile.validate_request({k:v for k,v in self.request.items() if k!=key})
        with self.assertRaises(ValueError):profile.validate_request({**self.request,'expected':'forged'})
        for key in self.job:
            with self.assertRaises(ValueError):profile.validate_job({k:v for k,v in self.job.items() if k!=key})
        for key,value in [('image','python:latest'),('program','changed'),('profile_sha256','0'*64),
                          ('source_sha256','0'*64),('acceptance_sha256','0'*64),('program_sha256','0'*64),('execution_authorized',True)]:
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_job({**self.job,key:value})
        with self.assertRaises(ValueError):profile.validate_job({**self.job,'approved':True})

    def test_observer_boundaries_and_program_stay_strict(self):
        text=self.job['program'];ast.parse(text);compile(text,'<never-invoked-worker>','exec')
        self.assertLess(len(text.encode()),100000)
        self.assertIn(self.source,self.request['source'])
        self.assertIn('value=_plain(observe_restock(value, _restock_inputs))',text)
        self.assertIn('new_list=type(value) is list',text)
        self.assertLess(text.index('_restock_inputs = input_containers(args)'),text.index("value = namespace[request['function']](*args)"))
        self.assertNotIn("namespace['observe_restock']",text)
        self.assertNotIn("namespace['input_containers']",text)
        self.assertNotIn("'expected':",text);self.assertNotIn(str(Path.cwd()),text)
        base=profile.harness.worker_program(self.request)
        for marker in ('\ndef worker_main(request_json):',
                       "        args = json.loads(json.dumps(vector['args'], allow_nan=False))",
                       'value=_plain(value), args_after=_plain(args)'):
            for changed in (base.replace(marker,'removed'),base+marker):
                with patch.object(profile.harness,'worker_program',return_value=changed),self.assertRaises(ValueError):profile.worker_program(self.request)
        for changed in ('no marker',base+'\nworker_main('):
            with patch.object(profile.harness,'worker_program',return_value=changed),self.assertRaises(ValueError):profile.worker_program(self.request)

    def test_program_is_deterministic_across_hash_seeds_without_running_worker(self):
        request={**self.request,'request_id':'0'*32}
        script=('import json,hashlib; from evaluations import restock_profile as p; '
                'r=json.loads('+repr(json.dumps(request))+'); print(hashlib.sha256(p.worker_program(r).encode()).hexdigest())')
        outputs=[subprocess.check_output([sys.executable,'-B','-c',script],text=True,timeout=20,
            cwd=Path(__file__).resolve().parent.parent,env={**os.environ,'PYTHONHASHSEED':seed}).strip() for seed in ('1','23')]
        self.assertEqual(outputs[0],outputs[1])
        self.assertEqual(outputs[0],hashlib.sha256(profile.worker_program(request).encode()).hexdigest())

    def test_missing_forged_or_false_identity_is_not_a_pass(self):
        for value in ({'result':{},'fresh':1},{'result':{}},{'result':{},'fresh':True,'passed':True},None):
            frames=self.frames();frames[2]['value']=value
            result=self.grade(frames);self.assertFalse(result['passed'])
            self.assertEqual(result['failure_domain'],'result_protocol')
            self.assertIsNone(result['score'])
        frames=self.frames();frames[2]['value']['fresh']=False
        result=self.grade(frames);self.assertFalse(result['passed']);self.assertEqual(result['passed_count'],7)
        self.assertEqual(result['failure_domain'],'functional_assertion')
        self.assertFalse(result['results'][0]['result_identity_valid'])
        self.assertTrue(result['results'][0]['value_matches'])

    def test_wrong_results_types_order_and_nested_mutation_fail(self):
        for kind in ('units','cost','bool','float','missing','extra','order'):
            frames=self.frames();value=frames[10]['value']['result']
            if kind=='units':value['total_units']+=1
            if kind=='cost':value['cost_cents']+=1
            if kind=='bool':frames[2]['value']['result']['total_units']=False
            if kind=='float':value['total_units']=5.0
            if kind=='missing':del value['cost_cents']
            if kind=='extra':value['extra']=1
            if kind=='order':value['shortages'].reverse()
            with self.subTest(kind=kind):self.assertFalse(self.grade(frames)['passed'])
        frames=self.frames();frames[10]['args_after'][0][0]['metadata']['keep'].append(2)
        result=self.grade(frames);self.assertFalse(result['passed']);self.assertFalse(result['results'][4]['arguments_unchanged'])

    def test_malformed_extra_reordered_stdout_fails(self):
        for kind in ('header','missing','extra','count','forged','index','missing_end','new_list'):
            frames=self.frames()
            if kind=='header':frames[0]['request_id']='f'*32
            if kind=='missing':del frames[1:3]
            if kind=='extra':frames+=frames[-1:]
            if kind=='count':frames[-1]['count']=7
            if kind=='forged':frames[2]['passed']=True
            if kind=='index':frames[2]['index']=True
            if kind=='missing_end':frames.pop()
            if kind=='new_list':frames[2]['new_list']=True
            with self.subTest(kind=kind):self.assertFalse(self.grade(frames)['passed'])
        for text in ('{}\n','not JSON\n','{"kind":1,"kind":2}\n','x'*65537,self.raw()['stdout']+'extra\n'):
            raw=self.raw();raw['stdout']=text;self.assertFalse(self.grade(raw=raw)['passed'])

    def test_runtime_compilation_timeout_policy_and_cleanup_failures(self):
        frames=self.frames();frames[2].update(status='runtime_error',value=None,args_after=None,error='ValueError: controlled')
        result=self.grade(frames);self.assertEqual(result['failure_domain'],'runtime');self.assertTrue(result['results'][1]['passed'])
        frames=self.frames()[:1]+[{'kind':'job_error','error':'SyntaxError: controlled'}]
        self.assertEqual(self.grade(frames)['failure_domain'],'compilation')
        for key,value in [('timed_out',True),('exit_status',1),('stderr','unexpected'),('output_truncated',True),
                          ('io_incomplete',True),('inspection',{}),('container_state',{}),('identity',{}),
                          ('policy_verification',['bad']),('cleanup',{'status':'removed','verified_absent':True})]:
            raw=self.raw();raw[key]=value;result=self.grade(raw=raw)
            with self.subTest(key=key):self.assertFalse(result['passed']);self.assertEqual(result['failure_domain'],'runtime_verification')
        after=copy.deepcopy(self.v);after['identity']['image_id']='changed'
        self.assertFalse(self.grade(after=after)['passed'])


if __name__=='__main__':unittest.main()
