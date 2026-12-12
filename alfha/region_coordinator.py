"""Mock-data-only coordinator. No transport, callback, client, CLI or live permit."""
import copy
import threading
import time

from evaluations.checkpoints import timestamp
from git_checkpoints import SafetyError
from region_request import build_region_request
from resource_readiness import check_readiness, workload_guard
from review_audit import _observe
from alfha.region_response import validate_region_response, RegionResponseError
from selected_regions import _digest

_KEY = object()


def prepare_mock_coordinator(handle, *, generation_profile):
    prepared = build_region_request(handle, generation_profile=generation_profile)
    return MockRegionCoordinator(_KEY, handle, prepared)


class MockRegionCoordinator:
    def __init__(self, key, handle, prepared):
        if key is not _KEY:
            raise SafetyError('Prepare a fresh mock coordinator; no loading or resume')
        self._handle, self._prepared = handle, copy.deepcopy(prepared)
        self._used = False
        self._lock = threading.Lock()
        self._result = {'mode': 'mock_response_only', 'status': 'prepared',
            'model_requests': 0, 'mock_attempts': 0, 'mock_responses_consumed': 0,
            'transport_instantiated': False, 'live_generation_authorized': False,
            'candidate_execution': False, 'source_application': False,
            'session_expired': False, 'ready_for_human_review': False,
            'payload_sha256': prepared['payload_sha256'], 'manifest_sha256': prepared['manifest_sha256'],
            'generation_profile': prepared['generation_profile'], 'errors': [],
            'staging_report_path': str(handle.report_path), 'failure_domain': None,
            'model_response_seconds': None, 'time_to_first_token_seconds': None}

    def view(self):
        if self._used:
            raise SafetyError('Mock coordinator consumed')
        return copy.deepcopy(self._prepared)

    def report(self):
        return copy.deepcopy(self._result)

    def _checkpoint(self):
        # Reuse the owned report's existing identity/link/digest/atomic-write guards.
        # Store only this coordinator's event; never duplicate the entire child report.
        self._handle._report['mock_coordination'] = self.report()
        try:
            self._handle._save()
        except BaseException:
            self._result.update(failure_domain='checkpoint_persistence', ready_for_human_review=False)
            raise

    def run(self, response, *, expected_payload_sha256, mocked_dependencies, mock_failure=None):
        with self._lock:
            if self._used:
                raise SafetyError('Mock coordinator consumed; no replay or retry')
            self._used = True
            begin = time.monotonic()
            self._result.update(status='mock_preflight', started_utc=timestamp())
            try:
                self._result['failure_domain'] = 'request_identity'
                if (expected_payload_sha256 != self._prepared['payload_sha256'] or
                        _digest(self._prepared['payload']) != self._prepared['payload_sha256']):
                    raise SafetyError('Expected request digest mismatch')
                fresh = build_region_request(self._handle, generation_profile=self._prepared['generation_profile'])
                if fresh != self._prepared:
                    raise SafetyError('Bound request evidence changed')
                self._checkpoint()
                with workload_guard('regression'):
                    self._result['failure_domain'] = 'infrastructure_resource'
                    self._result['resource_preflight'] = check_readiness('regression')
                    if self._result['resource_preflight'].get('ready') is not True:
                        raise SafetyError('Mock processing readiness unavailable')
                    self._result['failure_domain'] = 'dependency_fixture'
                    if (type(mocked_dependencies) is not dict or mocked_dependencies.get('mocked') is not True
                            or mocked_dependencies.get('ready') is not True
                            or mocked_dependencies.get('model') != self._prepared['payload']['model']):
                        raise SafetyError('Require explicit ready mock model evidence; no API check is performed')
                    self._result['mocked_dependencies'] = copy.deepcopy(mocked_dependencies)
                    self._result['failure_domain'] = 'infrastructure_source'
                    child = self._handle.report()
                    manifest = child['region_manifest']
                    _, snapshot, contents = _observe(manifest['request']['source_repository'],
                                                      manifest['request']['authorized_files'])
                    if snapshot != manifest['source_snapshot'] or contents != child['inspected_files']:
                        raise SafetyError('Source changed since request preparation')
                    self._result['source_preflight_verified'] = True
                    self._result.update(status='processing_mock_response', mock_attempts=1)
                    self._checkpoint()
                    self._result['failure_domain'] = 'simulated_transport'
                    if mock_failure is not None:
                        if response is not None or mock_failure not in ('timeout', 'interrupted', 'transport_error'):
                            raise SafetyError('Require a single explicit failure fixture without response data')
                        self._result['simulated_failure'] = mock_failure
                        raise SafetyError('Simulated ' + mock_failure + '; no server or client was contacted')
                    try:
                        verified = validate_region_response(response,
                            model=self._prepared['payload']['model'],
                            generation_profile=self._prepared['generation_profile'])
                    except RegionResponseError as exc:
                        self._result['failure_domain'] = exc.domain
                        if exc.raw is not None:
                            self._result.update(raw_mock_response=exc.raw, mock_responses_consumed=1)
                            self._checkpoint()
                        raise
                    self._result.update(raw_mock_response=verified['raw_response'], mock_responses_consumed=1,
                        supplied_response_metrics=verified['metrics'],
                        metrics_origin='Mock fixture values, not measured model performance')
                    text = verified['text']
                    self._result['status'] = 'mock_handoff'
                    self._checkpoint()
                # The adapter acquires its own guard and rechecks source/readiness.
                self._result['failure_domain'] = 'staging_or_static_validation'
                child = self._handle.stage(text)
                self._result.update(status=child['status'], ready_for_human_review=child['ready_for_human_review'],
                    staging_status=child['status'], workspace_discarded=child['workspace_discarded'],
                    source_unchanged=child['source_unchanged'])
                if child['ready_for_human_review']:
                    self._result['failure_domain'] = None
                elif child.get('resource_staging', {}).get('ready') is not True:
                    self._result['failure_domain'] = 'infrastructure_resource'
                elif child['source_unchanged'] is not True or child['workspace_discarded'] is not True:
                    self._result['failure_domain'] = 'staging_safety'
            except BaseException as exc:
                self._result.update(status='interrupted' if isinstance(exc, KeyboardInterrupt) else 'rejected',
                                    ready_for_human_review=False)
                self._result['errors'].append(type(exc).__name__ + ': ' + str(exc)[:1000])
            finally:
                try:
                    if not self._handle.report()['consumed']:
                        self._handle.cancel()
                except BaseException as exc:
                    self._result.update(status='rejected', ready_for_human_review=False)
                    self._result['errors'].append('Cancellation evidence unavailable: ' + str(exc)[:500])
                self._result.update(session_expired=True, completed_utc=timestamp(),
                                    mock_workflow_seconds=time.monotonic() - begin)
                self._checkpoint()  # Persistence failure propagates; no successful return.
            return self.report()
