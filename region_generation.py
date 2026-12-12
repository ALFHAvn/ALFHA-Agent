"""Explicit one-request region generation API; no CLI, saved approval or source apply."""
import copy
import json
import time
import threading

import httpx

from evaluations.checkpoints import timestamp
from evaluations.dependency_preflight import check_dependencies
from git_checkpoints import SafetyError
from region_request import build_region_request
from alfha.region_response import validate_region_response, RegionResponseError
from region_transport import RegionLoopbackTransport, _make_live_grant, ENDPOINT
from resource_readiness import check_readiness, workload_guard
from review_audit import _observe
from selected_regions import _digest
from coding_workflow import MODEL


class _Cancelled(Exception):
    pass


class LiveRegionReview:
    def __init__(self, handle, *, generation_profile, expected_model_digest, mock_http=None, clock=time.monotonic,
                 include_scope_example=False, include_selected_source=False, implementation_checklist=False, presentation='legacy', model=MODEL):
        if (not isinstance(expected_model_digest,str) or len(expected_model_digest)!=64
                or any(c not in '0123456789abcdef' for c in expected_model_digest)):
            raise SafetyError('Require an explicit expected installed model SHA-256 digest')
        if mock_http is not None and type(mock_http) is not httpx.MockTransport:
            raise SafetyError('Unsupported test transport')
        self._handle, self._http, self._clock = handle, mock_http, clock
        self._include_scope_example=include_scope_example
        self._include_selected_source=include_selected_source
        self._implementation_checklist=implementation_checklist
        self._presentation=presentation
        self._prepared=build_region_request(handle,generation_profile=generation_profile,include_scope_example=include_scope_example,include_selected_source=include_selected_source,implementation_checklist=implementation_checklist,presentation=presentation,model=model)
        self._expected_model_digest=expected_model_digest
        self._used=False;self._lock=threading.Lock()
        self._template=self._make_template()
        self._binding=copy.deepcopy(self._prepared)
        self._binding['manifest_sha256']=_digest({'regions':self._prepared['manifest_sha256'],
            'model_digest':expected_model_digest,'template':_digest(self._template)})
        self._result={'mode':'native_one_request' if mock_http is None else 'mock_http_live_route_test',
            'status':'awaiting_confirmation','model_requests':0,'mock_http_requests':0,
            'default_live_generation_enabled':False,'authorization_expired':False,
            'candidate_execution':'disabled','source_application':False,'ready_for_human_review':False,
            'payload_sha256':self._prepared['payload_sha256'],'manifest_sha256':self._prepared['manifest_sha256'],
            'template_sha256':_digest(self._template),'expected_model_digest':expected_model_digest,
            'report_path':str(handle.report_path),'errors':[],'time_to_first_token_seconds':None}

    def _make_template(self):
        report=self._handle.report();manifest=report['region_manifest']
        payload=copy.deepcopy(self._prepared['payload'])
        context=json.loads(payload['messages'][1]['content'])
        ids=list(context['selected_regions'])
        labels={region_id:'selected-region-'+str(i+1) for i,region_id in enumerate(ids)}
        context['selected_regions']={labels[k]:v for k,v in context['selected_regions'].items()}
        payload['messages'][1]['content']=json.dumps(context,ensure_ascii=True,indent=2)
        payload['format']['properties']['changes']['items']['properties']['region_id']['enum']=[labels[k] for k in ids]
        return {'schema_version':1,'allows_fresh_region_ids':True,'normalized_payload':payload,
            'request':manifest['request'],'source_snapshot':manifest['source_snapshot'],
            'file_hashes':manifest['file_hashes'],'regions':[
                {k:r[k] for k in ('filename','start_line','end_line','target_sha256')}
                for r in manifest['regions'].values()],
            'expected_model_digest':self._expected_model_digest,'prompt_version':self._prepared['prompt_version'],
            'endpoint':ENDPOINT,'http_timeout_seconds':180,'dispatch_window_seconds':60,
            'maximum_requests':1,'retries':0,'operation_budget':6}

    def template(self):
        """Task-template data only, never authority or a resumable live handle."""
        return copy.deepcopy(self._template)

    def preview(self):
        if self._used:raise SafetyError('Live review already consumed')
        return {'notice':'One local model request only; no execution or source application' if self._http is None else
                'MOCK HTTP TEST ONLY; no real model request',
            'regions':self._handle.preview(),'prepared_request':copy.deepcopy(self._prepared),
            'expected_model_digest':self._expected_model_digest,'template_sha256':_digest(self._template),
            'maximum_requests':1,'retries':0,'dispatch_window_seconds':60,'http_timeout_seconds':180}

    def report(self):return copy.deepcopy(self._result)

    def _save(self):
        self._handle._report['region_generation']=self.report()
        self._handle._save()

    def prompt(self, input_fn=input, emit=print):
        with self._lock:
            if self._used:raise SafetyError('One-request decision consumed; no retry')
            preview=self.preview();self._used=True
            grant=None;transport=None;begin=None
            try:
                emit(json.dumps(preview,ensure_ascii=True,indent=2))
                answer=input_fn('Type generate-one PAYLOAD_DIGEST, or cancel: ')
                if answer=='cancel':raise _Cancelled()
                if answer!='generate-one '+self._prepared['payload_sha256']:
                    raise SafetyError('Require exact current request digest; saved/offline approval is insufficient')
                begin=time.monotonic()
                grant=_make_live_grant(self._handle,self._binding,self._clock,native_allowed=self._http is None)
                grant.claim(self._handle,self._binding)
                self._result['confirmation']={'origin':'Explicit trusted caller input; human identity not authenticated',
                    'confirmed_utc':timestamp(),'scope':'One local text request and isolated review only'}
                self._save()
                with workload_guard('generation'):
                    self._result['failure_domain']='infrastructure_resource'
                    self._result['resource_preflight']=check_readiness('generation')
                    if self._result['resource_preflight'].get('ready') is not True:raise SafetyError('Generation resources unavailable')
                    self._result['failure_domain']='infrastructure_dependency'
                    deps=check_dependencies([self._prepared['payload']['model']],require_docker=False)
                    self._result['dependency_preflight']=deps
                    observed=deps.get('checks',{}).get('ollama_models',{}).get(self._prepared['payload']['model'],{}).get('evidence',{}).get('inventory',{}).get('digest')
                    if deps.get('ready') is not True or observed!=self._expected_model_digest:
                        raise SafetyError('Required API/model identity unavailable or changed')
                    self._result['failure_domain']='request_or_source_identity'
                    if (build_region_request(self._handle,generation_profile=self._prepared['generation_profile'],include_scope_example=self._include_scope_example,include_selected_source=self._include_selected_source,implementation_checklist=self._implementation_checklist,presentation=self._presentation,model=self._prepared['payload']['model'])!=self._prepared
                            or self._make_template()!=self._template):
                        raise SafetyError('Approved request/template changed')
                    child=self._handle.report();manifest=child['region_manifest']
                    _,snapshot,contents=_observe(manifest['request']['source_repository'],manifest['request']['authorized_files'])
                    if snapshot!=manifest['source_snapshot'] or contents!=child['inspected_files']:
                        raise SafetyError('Source changed before dispatch')
                    self._result['failure_domain']='infrastructure_resource'
                    self._result['resource_before_generation']=check_readiness('generation')
                    if self._result['resource_before_generation'].get('ready') is not True:raise SafetyError('Generation resources changed')
                    self._result.update(status='dispatch_pending',failure_domain='generation_transport')
                    self._save()
                    transport=RegionLoopbackTransport(mock_http=self._http)
                    start=time.monotonic()
                    try:response=transport.send_once(self._prepared,expected_payload_sha256=self._prepared['payload_sha256'],live_grant=grant)
                    finally:self._result['response_seconds']=time.monotonic()-start
                    self._result['responses_received']=1
                    try:
                        verified=validate_region_response(response,model=self._prepared['payload']['model'],
                            generation_profile=self._prepared['generation_profile'],implementation_checklist=self._implementation_checklist)
                    except RegionResponseError as exc:
                        self._result['failure_domain']=exc.domain
                        if exc.raw is not None:self._result['raw_response']=exc.raw;self._save()
                        raise
                    self._result.update(raw_response=verified['raw_response'],response_metrics=verified['metrics'],
                        metrics_origin='Ollama response' if self._http is None else 'Mock HTTP fixture',status='staging_handoff')
                    if self._implementation_checklist:
                        self._result['model_implementation_checklist']={'content':verified['implementation_checklist'],
                            'origin':'Untrusted model output; not independent acceptance or evidence of execution',
                            'acceptance_authority':False,'execution_authorized':False,'source_application_authorized':False}
                    self._save()
                # Adapter reacquires its own guard; never bypass its resource/source checks.
                self._result['failure_domain']='staging_or_static_validation'
                child=self._handle.stage(verified['text'])
                self._result.update(status=child['status'],ready_for_human_review=child['ready_for_human_review'],
                    workspace_discarded=child['workspace_discarded'],source_unchanged=child['source_unchanged'],
                    budget_used=child['budget_used'])
                if child['ready_for_human_review']:self._result['failure_domain']=None
                elif child.get('resource_staging',{}).get('ready') is not True:self._result['failure_domain']='infrastructure_resource'
                elif child['source_unchanged'] is not True or child['workspace_discarded'] is not True:
                    self._result['failure_domain']='staging_safety'
            except _Cancelled:self._result['status']='cancelled'
            except (EOFError,KeyboardInterrupt):self._result.update(status='interrupted',ready_for_human_review=False)
            except BaseException as exc:
                self._result.update(status='rejected',ready_for_human_review=False)
                self._result['errors'].append(type(exc).__name__+': '+str(exc)[:1000])
            finally:
                if grant is not None:grant.expire();self._result['approval']=grant.report()
                if transport is not None:
                    evidence=transport.report();self._result['transport']=evidence
                    self._result['model_requests']=evidence['model_requests']
                    self._result['mock_http_requests']=evidence['mock_http_requests']
                    if transport.received_response() is not None:self._result['responses_received']=1
                    if 'raw_response' not in self._result and transport.received_response() is not None:
                        received=transport.received_response()
                        try:
                            json.dumps(received,ensure_ascii=False,allow_nan=False).encode('utf-8')
                            self._result['raw_response']=received
                        except (UnicodeError,ValueError):
                            self._result['invalid_response_escaped_json']=json.dumps(received,ensure_ascii=True)
                if not self._handle.report()['consumed']:
                    try:self._handle.cancel()
                    except BaseException as exc:
                        self._result.update(status='rejected',ready_for_human_review=False)
                        self._result['errors'].append('Cancellation persistence failure: '+str(exc)[:500])
                self._result.update(authorization_expired=True,completed_utc=timestamp())
                if begin is not None:self._result['workflow_seconds']=time.monotonic()-begin
                self._save()
            return self.report()
