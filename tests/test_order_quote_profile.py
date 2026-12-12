"""Exact candidate as text, synthetic frames only; no candidate/worker invocation."""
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
from evaluations import order_quote_profile as profile
from tests.test_task_manager_profile import verification
from tests.test_docker_transport import FakeDocker


def source_text():
    return '''def price_order(lines, discount_cents, shipping_cents, free_shipping_cents):
    """Return the order breakdown in integer cents without mutating lines."""
    units = sum(line['quantity'] for line in lines)
    subtotal_cents = sum(line['unit_cents'] * line['quantity'] for line in lines)
    applied_discount_cents = min(discount_cents, subtotal_cents)
    discounted_subtotal = subtotal_cents - applied_discount_cents
    shipping_cents = shipping_cents if units > 0 and discounted_subtotal < free_shipping_cents else 0
    total_cents = discounted_subtotal + shipping_cents
    return {
        'units': units,
        'subtotal_cents': subtotal_cents,
        'discount_cents': applied_discount_cents,
        'shipping_cents': shipping_cents,
        'total_cents': total_cents
    }
'''


class OrderQuoteProfileTests(unittest.TestCase):
    def setUp(self):
        self.source=source_text(); self.job=profile.make_job({'pricing.py':self.source})
        self.request=self.job['request']; self.v=verification()

    def frames(self):
        frames=[{'kind':'start','version':1,'request_id':self.request['request_id'],'task_id':profile.TASK_ID}]
        for i,v in enumerate(profile.vectors()):
            frames.extend([{'kind':'vector_start','index':i},
                {'kind':'vector_result','index':i,'status':'returned','value':copy.deepcopy(v['expected']),
                 'args_after':copy.deepcopy(v['args']),'new_list':False,'error':None}])
        return frames+[{'kind':'end','count':12}]

    def raw(self,frames=None):
        doc=FakeDocker().doc
        return {'status':'completed','exit_status':0,'timed_out':False,'output_truncated':False,
            'io_incomplete':False,'stdout':'\n'.join(json.dumps(f) for f in (self.frames() if frames is None else frames))+'\n',
            'stderr':'','identity':self.v['identity'],'inspection':doc,'container_state':doc['State'],
            'policy_verification':[],'cleanup':{'status':'removed','verified_absent':True,'evidence':{'mock':True}}}

    def grade(self,frames=None,raw=None,job=None,after=None):
        return profile.grade(self.job if job is None else job,self.raw(frames) if raw is None else raw,
                             self.v,self.v if after is None else after)

    def test_twelve_synthetic_vectors_input_only_and_disabled_defaults(self):
        self.assertEqual(hashlib.sha256(self.source.encode()).hexdigest(),profile.SOURCE_HASH)
        self.assertEqual(len(self.request['vectors']),12)
        self.assertTrue(all(set(v)=={'args'} for v in self.request['vectors']))
        result=self.grade();self.assertTrue(result['passed']);self.assertEqual(result['passed_count'],12)
        self.assertFalse(profile.EXECUTION_ENABLED);self.assertFalse(self.job['execution_authorized'])
        with patch('subprocess.Popen',side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job,approved=True)['status'],'blocked')
        with self.assertRaises(ValueError):profile.harness.make_request(profile.TASK_ID,self.source)
        self.assertNotIn('evaluations.functional_worker',sys.modules)

    def test_source_paths_types_and_extra_files_fail_closed(self):
        for files in ({},{'../pricing.py':self.source},{'pricing.py':self.source,'README.md':''},
                      {'pricing.py':self.source+'\n'},{'pricing.py':self.source.encode()}):
            with self.assertRaises(ValueError):profile.make_request(files)

    def test_manifest_dependencies_and_policy_fail_closed(self):
        with patch.object(profile,'ACCEPTANCE_HASH','0'*64),self.assertRaises(ValueError):profile.vectors()
        for name in profile.DEPENDENCIES:
            with patch.object(profile,'DEPENDENCIES',{name:'0'*64}),self.assertRaises(ValueError):profile.vectors()
        with patch.object(profile.harness.policy,'validate_source',return_value={'static_policy_passed':False,'diagnostics':['denied']}):
            with self.assertRaisesRegex(ValueError,'policy rejected'):profile.make_request({'pricing.py':self.source})
            with self.assertRaisesRegex(ValueError,'policy rejected'):profile.validate_job(self.job)

    def test_request_and_job_tampering_fail_closed(self):
        for key,value in [('version',True),('source','changed'),('vectors',[]),('parameters',[]),
                          ('function','other'),('task_id','sum_even'),('request_id','bad')]:
            with self.subTest(key=key),self.assertRaises(ValueError):profile.validate_request({**self.request,key:value})
        request=copy.deepcopy(self.request);request['vectors'][0]['args'][1]=False
        with self.assertRaises(ValueError):profile.validate_request(request)
        with self.assertRaises(ValueError):profile.validate_request({**self.request,'expected':'forged'})
        for key in self.request:
            with self.assertRaises(ValueError):profile.validate_request({k:v for k,v in self.request.items() if k!=key})
        for key,value in [('image','python:latest'),('program','changed'),('profile_sha256','0'*64),
                          ('source_sha256','0'*64),('acceptance_sha256','0'*64),('program_sha256','0'*64),('execution_authorized',True)]:
            with self.assertRaises(ValueError):profile.validate_job({**self.job,key:value})
        for key in self.job:
            with self.assertRaises(ValueError):profile.validate_job({k:v for k,v in self.job.items() if k!=key})
        with self.assertRaises(ValueError):profile.validate_job({**self.job,'approved':True})

    def test_program_is_unchanged_worker_with_deterministic_bootstrap(self):
        text=self.job['program'];ast.parse(text);compile(text,'<never-invoked-worker>','exec')
        self.assertLess(len(text.encode()),100000)
        self.assertIn(profile.WORKER.read_text(encoding='utf-8'),text)
        self.assertNotIn("'expected':",text);self.assertNotIn(str(Path.cwd()),text)
        request={**self.request,'request_id':'0'*32}
        script=('import json,hashlib; from evaluations import order_quote_profile as p; '
                'r=json.loads('+repr(json.dumps(request))+'); print(hashlib.sha256(p.worker_program(r).encode()).hexdigest())')
        outputs=[subprocess.check_output([sys.executable,'-B','-c',script],text=True,timeout=20,
            cwd=Path(__file__).resolve().parent.parent,env={**os.environ,'PYTHONHASHSEED':seed}).strip() for seed in ('1','23')]
        self.assertEqual(outputs[0],outputs[1]);self.assertEqual(outputs[0],hashlib.sha256(profile.worker_program(request).encode()).hexdigest())
        for changed in ('no marker',profile.harness.worker_program(request)+'\nworker_main('):
            with patch.object(profile.harness,'worker_program',return_value=changed),self.assertRaises(ValueError):profile.worker_program(request)

    def test_wrong_computations_types_keys_and_missing_returns_fail(self):
        for kind in ('subtotal','discount','shipping','total','units','missing_return','missing_key','extra_key','bool','float'):
            frames=self.frames();row=frames[6]  # multiple_lines, nonzero quantities and shipping
            if kind in ('subtotal','discount','shipping','total'):row['value'][kind+'_cents']+=1
            if kind=='units':row['value']['units']+=1
            if kind=='missing_return':row['value']=None
            if kind=='missing_key':del row['value']['total_cents']
            if kind=='extra_key':row['value']['extra']=0
            if kind=='bool':frames[2]['value']['units']=False  # False == 0, but wrong exact type.
            if kind=='float':row['value']['units']=float(row['value']['units'])
            with self.subTest(kind=kind):self.assertFalse(self.grade(frames)['passed'])
        for index in (3,4,5,6,7,8,9):
            frames=self.frames();frames[2+2*index]['value']['shipping_cents']+=1
            self.assertFalse(self.grade(frames)['passed'])

    def test_deep_argument_mutation_fails(self):
        for kind in ('quantity','unit','order','extra'):
            frames=self.frames();args=frames[6]['args_after'];lines=args[0]
            if kind=='quantity':lines[0]['quantity']+=1
            if kind=='unit':lines[0]['unit_cents']+=1
            if kind=='order':lines.reverse()
            if kind=='extra':lines[0]['new']=1
            self.assertFalse(self.grade(frames)['passed'])

    def test_malformed_forged_incomplete_or_reordered_frames_fail(self):
        for kind in ('header','missing','extra','count','forged','index','missing_end'):
            frames=self.frames()
            if kind=='header':frames[0]['request_id']='f'*32
            if kind=='missing':del frames[1:3]
            if kind=='extra':frames+=frames[-1:]
            if kind=='count':frames[-1]['count']=11
            if kind=='forged':frames[2]['passed']=True
            if kind=='index':frames[2]['index']=True
            if kind=='missing_end':frames.pop()
            with self.subTest(kind=kind):self.assertFalse(self.grade(frames)['passed'])
        for text in ('{}\n','not JSON\n','{"kind":1,"kind":2}\n','x'*65537,self.raw()['stdout']+'extra\n'):
            raw=self.raw();raw['stdout']=text;self.assertFalse(self.grade(raw=raw)['passed'])

    def test_runtime_and_compilation_failures_are_separate(self):
        frames=self.frames();frames[2].update(status='runtime_error',value=None,args_after=None,error='ValueError: controlled')
        result=self.grade(frames);self.assertFalse(result['passed']);self.assertEqual(result['failure_domain'],'runtime')
        self.assertTrue(result['results'][1]['passed'])  # Existing worker continues later vectors.
        frames=self.frames()[:1]+[{'kind':'job_error','error':'SyntaxError: controlled'}]
        result=self.grade(frames);self.assertFalse(result['passed']);self.assertEqual(result['failure_domain'],'compilation')

    def test_transport_policy_and_cleanup_fail_closed(self):
        for key,value in [('timed_out',True),('exit_status',1),('stderr','unexpected'),('output_truncated',True),
                          ('io_incomplete',True),('inspection',{}),('container_state',{}),('identity',{}),
                          ('policy_verification',['bad']),('cleanup',{'status':'removed','verified_absent':True})]:
            raw=self.raw();raw[key]=value;result=self.grade(raw=raw)
            with self.subTest(key=key):self.assertFalse(result['passed']);self.assertEqual(result['failure_domain'],'runtime_verification')
        after=copy.deepcopy(self.v);after['identity']['image_id']='changed'
        self.assertFalse(self.grade(after=after)['passed'])


if __name__=='__main__':unittest.main()
