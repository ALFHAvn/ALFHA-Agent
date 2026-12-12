"""Installed SDK + mock HTTP only. No sockets or candidate execution."""
import json
import os
import unittest
from unittest.mock import patch

import httpx
import ollama

from git_checkpoints import SafetyError
import region_transport as transport
from alfha.review_generation import settings
from selected_regions import _digest


def prepared():
    payload = {'model':'qwen3:4b','stream':False,
        'format':{'type':'object','properties':{'version':{'type':'integer','const':3}}},
        'messages':[{'role':'system','content':'Fixture protocol'}, {'role':'user','content':'Fixture task'}],
        **settings('bounded-direct')}
    return {'payload':payload,'payload_sha256':_digest(payload),'generation_profile':'bounded-direct'}


def output():
    return {'model':'qwen3:4b','message':{'role':'assistant','content':'{"version":3,"changes":[]}'},
            'done':True,'done_reason':'stop','eval_count':10}


class LoopbackTransportTests(unittest.TestCase):
    def send(self, handler, data=None, **kwargs):
        data = prepared() if data is None else data
        mock = httpx.MockTransport(handler)
        wrapper = transport.RegionLoopbackTransport(mock_http=mock)
        self.last_wrapper = wrapper
        clients=[]
        def client(**options):
            instance=ollama.Client(**options);clients.append(instance);return instance
        with patch.object(transport,'Client',side_effect=client):
            try:result=wrapper.send_once(data,expected_payload_sha256=data['payload_sha256'])
            finally:
                for instance in clients:self.assertTrue(instance._client.is_closed)
        return wrapper,result,clients

    def test_sdk_serialization_loopback_timeout_and_environment_credentials(self):
        calls=[]
        def handler(request):
            calls.append(request)
            self.assertEqual(str(request.url),transport.ENDPOINT)
            self.assertEqual(request.method,'POST')
            self.assertNotIn('authorization',request.headers)
            self.assertNotIn('proxy-authorization',request.headers)
            self.assertNotIn('cookie',request.headers)
            self.assertEqual(request.headers['accept-encoding'],'identity')
            self.assertTrue(all(v==180 for v in request.extensions['timeout'].values()))
            body=json.loads(request.content)
            for key,value in prepared()['payload'].items():self.assertEqual(body[key],value)
            self.assertEqual(body.get('tools'),[])
            self.assertNotIn('TEST-ONLY-SECRET',request.content.decode())
            return httpx.Response(200,json=output())
        with patch.dict(os.environ,{'OLLAMA_HOST':'https://invalid.example',
                'HTTP_PROXY':'http://invalid.example:9999','OLLAMA_API_KEY':'TEST-ONLY-SECRET'}):
            wrapper,result,clients=self.send(handler)
        self.assertEqual(result['message']['content'],output()['message']['content'])
        self.assertEqual(len(calls),1)
        self.assertFalse(clients[0]._client.follow_redirects)
        self.assertTrue(wrapper.report()['client_close_completed'])
        self.assertEqual(wrapper.report()['model_requests'],0)
        self.assertTrue(wrapper.report()['expired'])
        with self.assertRaises(SafetyError):wrapper.send_once(prepared(),expected_payload_sha256=prepared()['payload_sha256'])

    def test_native_or_nonmock_transport_rejected_before_client_creation(self):
        for mock in (None,object()):
            wrapper=transport.RegionLoopbackTransport(mock_http=mock)
            with patch.object(transport,'Client',side_effect=AssertionError('No native client')):
                with self.assertRaises(SafetyError):wrapper.send_once(prepared(),expected_payload_sha256=prepared()['payload_sha256'])
            self.assertTrue(wrapper.report()['expired'])
            self.assertFalse(wrapper.report()['client_created'])

    def test_unsafe_payload_options_rejected_even_with_matching_digest(self):
        for key,value in (('tools',[{}]),('host','https://invalid.example'),('stream',True),
                          ('model','other:model'),('options',{'temperature':0,'num_ctx':9999}),('think',True),
                          ('think',0),('options',{'temperature':False,'num_ctx':8192,'num_predict':4096})):
            data=prepared();data['payload'][key]=value;data['payload_sha256']=_digest(data['payload'])
            wrapper=transport.RegionLoopbackTransport(mock_http=httpx.MockTransport(lambda _:self.fail('No HTTP')))
            with self.assertRaises(SafetyError):wrapper.send_once(data,expected_payload_sha256=data['payload_sha256'])
            self.assertFalse(wrapper.report()['client_created'])

    def test_digest_mismatch_cannot_dispatch(self):
        wrapper=transport.RegionLoopbackTransport(mock_http=httpx.MockTransport(lambda _:self.fail('No HTTP')))
        with self.assertRaises(SafetyError):wrapper.send_once(prepared(),expected_payload_sha256='changed')
        self.assertEqual(wrapper.report()['mock_http_requests'],0)

    def test_redirect_not_followed_and_client_closed(self):
        calls=[]
        def handler(request):
            calls.append(str(request.url))
            return httpx.Response(307,headers={'Location':'https://invalid.example/private'})
        with self.assertRaises(ollama.ResponseError) as failed:self.send(handler)
        self.assertEqual(failed.exception.status_code,307)
        self.assertEqual(calls,[transport.ENDPOINT])

    def test_timeout_connection_interrupt_and_http_error_close_client(self):
        for error,expected in ((httpx.ReadTimeout('Controlled mock timeout'),httpx.ReadTimeout),
                               (httpx.ConnectError('Controlled mock connect error'),ConnectionError),
                               (KeyboardInterrupt(),KeyboardInterrupt)):
            def handler(request):raise error
            with self.subTest(error=type(error).__name__),self.assertRaises(expected):self.send(handler)
            self.assertTrue(self.last_wrapper.report()['client_close_completed'])
            self.assertTrue(self.last_wrapper.report()['expired'])
            self.assertEqual(self.last_wrapper.report()['mock_http_requests'],1)
        with self.assertRaises(ollama.ResponseError) as failed:
            self.send(lambda _:httpx.Response(503,json={'error':'Controlled unavailability'}))
        self.assertEqual(failed.exception.status_code,503)

    def test_malformed_json_and_model_metadata_are_not_executed(self):
        with self.assertRaises(ValueError):self.send(lambda _:httpx.Response(200,text='{'))
        _,result,_=self.send(lambda _:httpx.Response(200,json={'model':'other:model',
            'message':{'role':'assistant','content':'raise RuntimeError("Do not execute")'},'done':False}))
        # Transport parses bytes only; coordinator must reject metadata/content.
        self.assertFalse(result['done'])
        self.assertEqual(result['model'],'other:model')

    def test_response_bound_applies_without_content_length(self):
        closed=[]
        class Stream(httpx.SyncByteStream):
            def __iter__(self):
                yield b'x'*150000
                yield b'x'*150000
            def close(self):closed.append(True)
        with self.assertRaises(SafetyError):self.send(lambda _:httpx.Response(200,stream=Stream()))
        self.assertTrue(closed)

    def test_compressed_response_rejected_before_decoding(self):
        with self.assertRaises(SafetyError):
            self.send(lambda _:httpx.Response(200,headers={'Content-Encoding':'gzip'},stream=httpx.ByteStream(b'not decoded')))

    def test_standard_profile_keeps_settings_without_thinking_override(self):
        data=prepared();data['generation_profile']='standard'
        data['payload'].pop('think');data['payload']['options']=settings('standard')['options']
        data['payload_sha256']=_digest(data['payload'])
        def handler(request):
            body=json.loads(request.content)
            self.assertNotIn('think',body)
            self.assertNotIn('num_predict',body['options'])
            self.assertEqual(body['options'],{'temperature':0,'num_ctx':8192})
            return httpx.Response(200,json=output())
        self.send(handler,data)

    def test_endpoint_guard_blocks_unexpected_sdk_routing(self):
        mock=httpx.MockTransport(lambda _:self.fail('Wrong endpoint must not dispatch'))
        wrapper=transport.RegionLoopbackTransport(mock_http=mock)
        clients=[]
        def redirected(**kwargs):
            kwargs['host']='https://invalid.example';client=ollama.Client(**kwargs);clients.append(client);return client
        with patch.object(transport,'Client',side_effect=redirected):
            with self.assertRaises(SafetyError):wrapper.send_once(prepared(),expected_payload_sha256=prepared()['payload_sha256'])
        self.assertEqual(wrapper.report()['mock_http_requests'],0)
        self.assertTrue(clients[0]._client.is_closed)

    def test_client_construction_or_close_failure_expires_attempt(self):
        wrapper=transport.RegionLoopbackTransport(mock_http=httpx.MockTransport(lambda _:httpx.Response(200,json=output())))
        with patch.object(transport,'Client',side_effect=OSError('Controlled init failure')):
            with self.assertRaises(OSError):wrapper.send_once(prepared(),expected_payload_sha256=prepared()['payload_sha256'])
        self.assertTrue(wrapper.report()['expired'])
        mock=httpx.MockTransport(lambda _:httpx.Response(200,json=output()))
        wrapper=transport.RegionLoopbackTransport(mock_http=mock)
        with patch.object(mock,'close',side_effect=OSError('Controlled close failure')):
            with self.assertRaises(OSError):wrapper.send_once(prepared(),expected_payload_sha256=prepared()['payload_sha256'])
        self.assertTrue(wrapper.report()['client_close_attempted'])
        self.assertFalse(wrapper.report()['client_close_completed'])
        self.assertTrue(wrapper.report()['expired'])


if __name__=='__main__':unittest.main()
