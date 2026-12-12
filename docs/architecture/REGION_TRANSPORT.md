# Installed-SDK loopback transport — verified with mock HTTP

`region_transport.RegionLoopbackTransport` exercises the actual installed Ollama
SDK through explicit `httpx.MockTransport`. Native dispatch now requires a distinct
claimed live grant from [REGION_GENERATION.md](REGION_GENERATION.md); omitting a grant or supplying a
mock grant still rejects before native client creation. No persistent enable flag
or transport CLI exists. No native request has been run during development tests.
A payload digest or saved JSON never grants generation authorization.

## Fixed behavior

`send_once(prepared_request, expected_payload_sha256=...)` consumes one attempt,
including rejected input. It verifies the frozen digest, exact allowed payload
fields, qwen3:4b, stream=false, two system/user messages, v3 schema and explicit
profile settings. Canonical JSON comparison distinguishes booleans from numbers;
think=0 cannot substitute for think=false. Host, tools, proxy and other SDK/client
options are not accepted from proposal or payload data.

The SDK is configured with explicit loopback host, trust_env=false,
follow_redirects=false and the unchanged 180-second HTTP operation timeout. A
request hook permits only one POST to http://127.0.0.1:11434/api/chat. Redirects
are errors, not a second destination. No retry is implemented.

Local SDK inspection confirmed that its base client reads OLLAMA_API_KEY even
when proxy environment inheritance is disabled. The wrapper supplies a truthy
nonsecret placeholder to prevent that key being installed as authentication,
then strips authorization, proxy-authorization and cookie headers before dispatch.
Tests use a dummy environment key and prove it is not sent; no actual machine key
was inspected or reported. Other existing client call sites are unchanged.

Accept-Encoding is identity. Compressed responses are rejected before decoding.
A public HTTPX transport/byte-stream wrapper bounds retained raw response bytes
to 262,144, including when Content-Length is missing; an over-limit chunk is not
yielded to the SDK JSON reader. Source/proposal validation still has its separate
65,536-byte bound in the controller. Unknown compression is not silently accepted.

The SDK client is closed in finally on success, status/parse/connection errors,
timeout and interruption. A closure failure propagates and is not retried or
reported as confirmed closure. Constructor failure also consumes the attempt.
Transport evidence records zero real model requests, mock HTTP count, closure
state, failure class, response-byte observations and expiry. No caller data can
enable native networking. Same-process monkeypatching is not a security boundary.

## Verification and limits

The first 11-test run had ten passes and one fixture error: HTTPX eagerly decoded
the fake gzip body during fixture construction, before the wrapper could inspect
it. Changing that fixture to a stream exercised the intended rejection path.
The original failed log remains preserved.

The corrected transport/request compatibility run passed 19/19 in 16.640 seconds
(12 transport cases and seven request-builder cases). A subsequent strict JSON
type refinement passed all 12 transport cases again; these counts overlap.
There was no full regression suite run, actual socket request or model generation.

Tests exercise actual installed Client/chat serialization with mock HTTP, fixed
endpoint and timeout extensions, environment-host/proxy/key suppression, unsafe
payload rejection, redirect refusal, typed timeout/connection/interruption
failures, JSON errors, bounded streaming, compression rejection and client
init/close failures. They assert the actual underlying HTTPX client is closed.
Transport success only means bytes were parsed; deliberately wrong completion
metadata remains data for the coordinator to reject. Candidate code never runs.

Mock timeout tests do not measure 180-second enforcement, real server cancellation,
GPU residency or runtime readiness. Client contract/cleanup is verified for this
installed SDK; real native transport availability is not. Existing Docker and
source-application restrictions, fixtures and default settings stay unchanged.

Evidence under evaluations/runs: `region_transport_tests.log` (original failure),
`region_transport_final_tests.log`, `region_transport_strict_tests.log` and their
corresponding readiness JSON. Test-owned staging from request-builder fixtures
is discarded; historical Task Manager sources/evidence remain untouched.

Next: review the concrete one-use human authorization and native-transport handoff
before enabling any live route. Reuse the proven guards; do not route a real model
response through the mock-only coordinator or treat an old preview as a permit.
Only after a reviewed implementation and fresh explicit approval may one newly
frozen Task Manager region request be sent. No benchmark campaign is proposed.
The [one-use handoff specification](REGION_GENERATION_APPROVAL.md) now resolves
scope, expiry and saved-plan/current-ID distinctions. It does not enable native
networking or create live authority. Its mock-only implementation is described below.
The optional mock_grant parameter is now exercised by [REGION_HANDOFF.md](REGION_HANDOFF.md): its
deadline is checked at dispatch and it expires on exit. Saved grant dictionaries
are rejected, and native networking still rejects even a valid mock grant.
The distinct live API is now documented in [REGION_GENERATION.md](REGION_GENERATION.md). It requires
fresh confirmation, real dependency/source/resource checks and single dispatch;
default behavior without a live grant remains disabled. Tests use mock backends.
