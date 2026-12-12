"""Owner-confirmation handoff through mock HTTP only. No CLI or native enablement."""
import copy
import json
import threading
import time

import httpx

from evaluations.checkpoints import timestamp
from git_checkpoints import SafetyError
from alfha.region_coordinator import prepare_mock_coordinator
from region_request import build_region_request
from region_transport import RegionLoopbackTransport, _make_mock_grant
from resource_readiness import check_readiness, workload_guard
from review_audit import _observe


class _Cancelled(Exception):
    pass


class MockApprovalHandoff:
    def __init__(self, handle, *, generation_profile, mock_http, clock=time.monotonic):
        if type(mock_http) is not httpx.MockTransport:
            raise SafetyError('Native handoff disabled; explicit mock HTTP required')
        self._handle, self._http, self._clock = handle, mock_http, clock
        self._job = prepare_mock_coordinator(handle, generation_profile=generation_profile)
        self._prepared = self._job.view()
        self._used = False
        self._lock = threading.Lock()
        self._result = {'mode':'mock_http_approval_simulation','status':'prepared',
            'model_requests':0,'live_generation_authorized':False,'candidate_execution':False,
            'source_application':False,'session_expired':False,'ready_for_human_review':False,
            'payload_sha256':self._prepared['payload_sha256'],'manifest_sha256':self._prepared['manifest_sha256'],
            'report_path':str(handle.report_path),'errors':[]}

    def preview(self):
        if self._used:
            raise SafetyError('Mock handoff consumed')
        return {'notice':'MOCK HTTP ONLY; this is not a live generation approval',
            'regions':self._handle.preview(),'prepared_request':copy.deepcopy(self._prepared),
            'maximum_requests':1,'retries':0,'dispatch_window_seconds':60,'http_timeout_seconds':180}

    def report(self):
        return copy.deepcopy(self._result)

    def _save(self):
        self._handle._report['mock_approval_handoff'] = self.report()
        self._handle._save()

    def prompt(self, *, mocked_dependencies, input_fn=input, emit=print):
        with self._lock:
            if self._used:
                raise SafetyError('Mock handoff consumed; no retry')
            preview = self.preview()
            self._used = True
            grant = None
            transport = None
            try:
                emit(json.dumps(preview,ensure_ascii=True,indent=2))
                answer=input_fn('MOCK ONLY: type generate-one PAYLOAD_DIGEST, or cancel: ')
                if answer=='cancel':
                    raise _Cancelled()
                if answer!='generate-one '+self._prepared['payload_sha256']:
                    raise SafetyError('Require exact current request digest; offline/review decisions are not generation confirmation')
                grant=_make_mock_grant(self._handle,self._prepared,self._clock)
                self._result['confirmation']={'origin':'Mock HTTP control input; human identity not authenticated',
                    'confirmed_utc':timestamp(),'scope':'One mock dispatch only, never native networking'}
                grant.claim(self._handle,self._prepared)
                self._save()
                with workload_guard('generation'):
                    self._result['resource_preflight']=check_readiness('generation')
                    if self._result['resource_preflight'].get('ready') is not True:
                        raise SafetyError('Generation-class resource readiness unavailable; no mock POST')
                    if (type(mocked_dependencies) is not dict or mocked_dependencies.get('mocked') is not True
                            or mocked_dependencies.get('ready') is not True
                            or mocked_dependencies.get('model')!=self._prepared['payload']['model']):
                        raise SafetyError('Require matching mock dependency fixture, never real-readiness claims')
                    if build_region_request(self._handle,generation_profile=self._prepared['generation_profile'])!=self._prepared:
                        raise SafetyError('Prepared request changed')
                    child=self._handle.report();manifest=child['region_manifest']
                    _,snapshot,contents=_observe(manifest['request']['source_repository'],manifest['request']['authorized_files'])
                    if snapshot!=manifest['source_snapshot'] or contents!=child['inspected_files']:
                        raise SafetyError('Source changed after confirmation')
                    self._result['status']='mock_dispatch_pending';self._save()
                    transport=RegionLoopbackTransport(mock_http=self._http)
                    response=transport.send_once(self._prepared,
                        expected_payload_sha256=self._prepared['payload_sha256'],mock_grant=grant)
                # No nested generation/regression guard: reuse proven mock coordinator.
                coordinated=self._job.run(response,expected_payload_sha256=self._prepared['payload_sha256'],
                                           mocked_dependencies=mocked_dependencies)
                self._result.update(status=coordinated['status'],ready_for_human_review=coordinated['ready_for_human_review'],
                    coordination_status=coordinated['status'])
            except _Cancelled:
                self._result.update(status='cancelled',ready_for_human_review=False)
            except (EOFError,KeyboardInterrupt):
                self._result.update(status='interrupted',ready_for_human_review=False)
            except BaseException as exc:
                self._result.update(status='rejected',ready_for_human_review=False)
                self._result['errors'].append(type(exc).__name__+': '+str(exc)[:1000])
            finally:
                if grant is not None:
                    grant.expire();self._result['mock_grant']=grant.report()
                if transport is not None:self._result['transport']=transport.report()
                if not self._handle.report()['consumed']:
                    try:self._handle.cancel()
                    except BaseException as exc:
                        self._result.update(status='rejected',ready_for_human_review=False)
                        self._result['errors'].append('Cancellation persistence failure: '+str(exc)[:500])
                self._result.update(session_expired=True,completed_utc=timestamp())
                self._save()
            return self.report()
