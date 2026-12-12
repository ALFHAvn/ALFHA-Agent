"""Fixed loopback transport; native dispatch requires a distinct one-use live grant.

No saved payload/digest or mock grant enables native networking by itself.
"""
import copy
import json
import threading
import math

import httpx
from ollama import Client, ResponseError

from region_request import REGION_MODELS
from git_checkpoints import SafetyError
from proposal_protocol import MAX_RESPONSE_BYTES
from alfha.review_generation import settings, TIMEOUT_SECONDS
from selected_regions import _digest

ENDPOINT = 'http://127.0.0.1:11434/api/chat'
MAX_RESPONSE_WIRE_BYTES = MAX_RESPONSE_BYTES * 4
_GRANT_KEY = object()


class _DispatchGrant:
    """Trusted in-memory control object, not authenticated or serializable authority."""
    mode = None
    _native_allowed = False
    def __init__(self, key, handle, prepared, clock):
        if key is not _GRANT_KEY:
            raise SafetyError('No grant loading or reconstruction')
        self._handle, self._payload = handle, prepared['payload_sha256']
        self._manifest = prepared['manifest_sha256']
        self._clock = clock
        self._confirmed = clock()
        self._claimed = self._dispatched = self._expired = False
        self._lock = threading.Lock()

    def _check(self, payload):
        elapsed = self._clock() - self._confirmed
        if (self._expired or payload != self._payload or not math.isfinite(elapsed)
                or elapsed < 0 or elapsed >= 60):
            self._expired = True
            raise SafetyError('Dispatch approval expired or mismatched')

    def claim(self, handle, prepared):
        with self._lock:
            if self._claimed:
                raise SafetyError('Approval already claimed')
            self._claimed = True  # Consume even a failed claim.
            self._check(prepared['payload_sha256'])
            if handle is not self._handle or prepared['manifest_sha256'] != self._manifest:
                self._expired = True
                raise SafetyError('Approval belongs to a different handle/manifest')

    def check_dispatch(self, payload):
        with self._lock:
            self._check(payload)
            if not self._claimed or self._dispatched:
                self._expired = True
                raise SafetyError('Require one claimed dispatch')

    def dispatch(self, payload):
        with self._lock:
            self._check(payload)
            if not self._claimed or self._dispatched:
                self._expired = True
                raise SafetyError('Dispatch already used or unclaimed')
            self._dispatched = True

    def expire(self):
        with self._lock:
            self._expired = True

    def report(self):
        return {'mode':self.mode,'dispatch_window_seconds':60,
            'claimed':self._claimed,'dispatched':self._dispatched,'expired':self._expired,
            'native_request_permitted':self._native_allowed,
            'live_generation_authorized':self._native_allowed and self._claimed and not self._expired and not self._dispatched}


class _MockDispatchGrant(_DispatchGrant):
    mode = 'mock_http_only'


class _LiveDispatchGrant(_DispatchGrant):
    mode = 'one_live_request'


def _make_mock_grant(handle, prepared, clock):
    return _MockDispatchGrant(_GRANT_KEY, handle, prepared, clock)


def _make_live_grant(handle, prepared, clock, *, native_allowed):
    grant = _LiveDispatchGrant(_GRANT_KEY, handle, prepared, clock)
    grant._native_allowed = native_allowed is True
    return grant


class _BoundedStream(httpx.SyncByteStream):
    def __init__(self, stream, evidence):
        self._stream, self._evidence = stream, evidence

    def __iter__(self):
        total = 0
        for chunk in self._stream:
            total += len(chunk)
            self._evidence['response_bytes_observed'] = total
            if total > MAX_RESPONSE_WIRE_BYTES:
                raise SafetyError('Response exceeds bounded wire-byte limit')
            yield chunk

    def close(self):
        self._stream.close()


class _BoundedTransport(httpx.BaseTransport):
    def __init__(self, inner, evidence):
        self._inner, self._evidence = inner, evidence

    def handle_request(self, request):
        response = self._inner.handle_request(request)
        if response.headers.get('content-encoding', 'identity').lower() != 'identity':
            response.close()
            raise SafetyError('Compressed responses are unsupported; require identity encoding')
        return httpx.Response(response.status_code, headers=response.headers,
            stream=_BoundedStream(response.stream, self._evidence), extensions=response.extensions)

    def close(self):
        self._inner.close()


class RegionLoopbackTransport:
    def __init__(self, *, mock_http=None):
        self._mock_http = mock_http
        self._used = False
        self._received = None
        self._lock = threading.Lock()
        self._evidence = {'mode': 'mock_http_only', 'native_network_enabled': False,
            'model_requests': 0, 'mock_http_requests': 0, 'expired': False,
            'client_created': False, 'client_close_attempted': False, 'client_close_completed': False,
            'timeout_seconds': TIMEOUT_SECONDS, 'timeout_scope': 'HTTP operation, not total wall deadline',
            'response_wire_limit_bytes': MAX_RESPONSE_WIRE_BYTES,
            'status': 'prepared', 'server_cancellation_verified': None}

    def report(self):
        return copy.deepcopy(self._evidence)

    def received_response(self):
        return copy.deepcopy(self._received)

    def send_once(self, prepared, *, expected_payload_sha256, mock_grant=None, live_grant=None):
        with self._lock:
            if self._used:
                raise SafetyError('Transport attempt expired; no retry')
            self._used = True
            self._evidence['status'] = 'rejected'
            client = None
            inner = None
            grant = live_grant if live_grant is not None else mock_grant
            native = self._mock_http is None
            try:
                if mock_grant is not None and live_grant is not None:
                    raise SafetyError('Ambiguous approval kinds')
                if native and (type(live_grant) is not _LiveDispatchGrant or live_grant._native_allowed is not True):
                    raise SafetyError('Native region transport disabled; only explicit mock HTTP is supported')
                if not native and type(self._mock_http) is not httpx.MockTransport:
                    raise SafetyError('Unsupported HTTP transport')
                if type(prepared) is not dict or type(prepared.get('payload')) is not dict:
                    raise SafetyError('Require frozen request-builder data')
                payload = copy.deepcopy(prepared['payload'])
                digest = _digest(payload)
                if digest != expected_payload_sha256 or digest != prepared.get('payload_sha256'):
                    raise SafetyError('Approved payload digest mismatch')
                if mock_grant is not None:
                    if type(mock_grant) is not _MockDispatchGrant:
                        raise SafetyError('Require live in-memory mock grant, never saved data')
                if live_grant is not None and type(live_grant) is not _LiveDispatchGrant:
                    raise SafetyError('Require distinct in-memory live approval')
                if grant is not None:
                    grant.check_dispatch(digest)
                options = settings(prepared.get('generation_profile'))
                if (set(payload) != {'model', 'stream', 'format', 'messages', *options}
                        or payload['model'] not in REGION_MODELS or payload['stream'] is not False
                        or _digest({key: payload[key] for key in options}) != _digest(options)):
                    raise SafetyError('Unsupported payload fields, model, streaming or generation settings')
                messages = payload['messages']
                if (type(messages) is not list or len(messages) != 2
                        or any(type(m) is not dict or set(m) != {'role', 'content'}
                               or not isinstance(m['content'], str) for m in messages)
                        or [m['role'] for m in messages] != ['system', 'user']
                        or type(payload['format']) is not dict
                        or payload['format'].get('properties', {}).get('version', {}).get('const') != 3):
                    raise SafetyError('Require the structured region schema and exact two-message request')
                if len(json.dumps(payload, ensure_ascii=True).encode()) > MAX_RESPONSE_BYTES:
                    raise SafetyError('Payload exceeds existing byte limit')
                self._evidence['payload_sha256'] = digest

                def request_guard(request):
                    if (request.method != 'POST' or str(request.url) != ENDPOINT
                            or self._evidence['mock_http_requests'] or self._evidence['model_requests']):
                        raise SafetyError('Only one fixed loopback chat POST is permitted')
                    for name in ('authorization', 'proxy-authorization', 'cookie'):
                        request.headers.pop(name, None)
                    if grant is not None:
                        grant.dispatch(digest)  # Recheck deadline at the actual POST boundary.
                    self._evidence['model_requests' if native else 'mock_http_requests'] += 1

                # Truthy placeholder prevents the SDK from loading OLLAMA_API_KEY
                # into headers; the request hook removes it before dispatch.
                inner = httpx.HTTPTransport(retries=0, trust_env=False) if native else self._mock_http
                self._evidence.update(mode='native_one_request' if native else 'mock_http_only',
                    native_transport_used=native, native_network_enabled=native)
                client = Client(host='http://127.0.0.1:11434', timeout=TIMEOUT_SECONDS,
                    trust_env=False, follow_redirects=False,
                    transport=_BoundedTransport(inner, self._evidence),
                    headers={'Authorization': 'ALFHA-LOCAL-NO-CREDENTIALS', 'Accept-Encoding': 'identity'},
                    event_hooks={'request': [request_guard]})
                self._evidence['client_created'] = True
                try:
                    response = client.chat(**payload)
                    result = response.model_dump(mode='json')
                    self._received = copy.deepcopy(result)
                finally:
                    self._evidence['client_close_attempted'] = True
                    client.close()
                    self._evidence['client_close_completed'] = True
                self._evidence['status'] = 'native_http_completed' if native else 'mock_http_completed'
                return result
            except BaseException as exc:
                self._evidence['error_type'] = type(exc).__name__
                if isinstance(exc, httpx.TimeoutException):
                    self._evidence['failure_domain'] = 'mock_transport_timeout'
                elif isinstance(exc, ResponseError):
                    self._evidence.update(failure_domain='mock_http_status', http_status=exc.status_code)
                elif isinstance(exc, KeyboardInterrupt):
                    self._evidence['failure_domain'] = 'interrupted'
                elif client is not None:
                    self._evidence['failure_domain'] = 'mock_transport_or_response'
                else:
                    self._evidence['failure_domain'] = 'request_or_disabled_transport'
                raise
            finally:
                self._evidence['expired'] = True
                self._evidence['native_network_enabled'] = False
                try:
                    if client is None and inner is not None:
                        inner.close()
                finally:
                    if type(grant) in (_MockDispatchGrant, _LiveDispatchGrant):
                        grant.expire()
                        self._evidence['live_approval' if type(grant) is _LiveDispatchGrant else 'mock_approval'] = grant.report()
