# One-use confirmation handoff — mock HTTP implementation

`alfha.region_handoff.MockApprovalHandoff` connects the live-handle request builder,
approval simulation, installed SDK mock transport and existing mock coordinator.
It requires an explicit httpx.MockTransport. Native networking remains disabled;
there is no new CLI, persistent enable flag, live permit or source-write path.

The preview displays the exact task/source/regions, complete prepared payload,
current manifest/payload digests, profile and limits. Its notice and prompt say
MOCK HTTP ONLY. Typing `generate-one PAYLOAD_DIGEST` confirms one mock dispatch;
cancel, EOF, incorrect digest or a stage-offline phrase cannot dispatch. Test-
injected input is not authenticated human approval for a real model request.

## Binding and expiry

A private in-memory mock grant binds the actual handle identity and exact request
and manifest digests. It is claimed once before preflight, including failures.
The dispatch window is 60 seconds on a monotonic clock; at or beyond 60 seconds,
negative elapsed time or an unverified/nonfinite clock value fails closed.
Dispatch is checked again in the transport hook immediately before POST, not just
before client initialization. One successful claim cannot dispatch twice.

Cancel/interruption and every completed/failed attempt end the handoff. The grant
expires after transport and in the handoff's finally cleanup. Expiry prevents
another dispatch but does not retroactively cancel a request already dispatched;
the HTTP operation timeout stays 180 seconds. No retry, correction or renewal.
Saved JSON cannot construct a grant or handoff. Private attributes are not an
authentication/security boundary against trusted same-process Python code.

The transport accepts this optional mock grant only in its existing mock-HTTP
path. Even a valid claimed mock grant cannot enable native networking. Tests
explicitly reject that combination before creating a client. No live generation
authority is minted anywhere in this implementation.

## Preflight and staging

After confirmation the handoff uses the generation workload guard and generation-
class memory checks, then validates explicit mock dependency evidence and fresh
guarded source state. The mock dependencies are not real Ollama readiness proof.
Any failed check consumes/ends the confirmation without a POST. Payload identity
is rebuilt from the same live handle; altered context cannot be silently adopted.

The installed SDK sends one mock HTTP request with the already tested endpoint,
credential, response-size and client-closure guards. The generation guard is
released before the mock coordinator acquires its processing guard and the
offline adapter reacquires its staging guard. No nested-lock bypass is introduced.
Completed response data still must pass strict completion/proposal gates before
temporary staging. Client closure does not prove actual server cancellation;
no real server exists in these tests.

Results always record model_requests=0, live_generation_authorized=false,
candidate_execution=false and source_application=false. Mock HTTP counts,
confirmation provenance, claim/dispatch/expiry, transport evidence and coordinator
status stay separate. All evidence is nested into the existing owned report with
its identity/link/digest/atomic-write checks. Checkpoint failures propagate; no
successful persistence is invented. Partial/lost checkpoints restore no permission.

## Actual verification

25/25 focused tests passed in 52.360 seconds: five grant tests, eight handoff tests
and 12 unchanged SDK transport cases. They cover bound identities, wrong digests,
expiry/clock reversal, concurrent claims, cancellation/EOF, saved-data rejection,
resource/dependency/source failures, delayed client initialization, non-nested
guards, completion rejection, checkpoint failure, native-path refusal and cleanup.
All model output is fixture data and proposed Python/tests remain unexecuted.
No full regression run or real model/latency result is claimed.

Evidence: `evaluations/runs/region_handoff_readiness.json` and
`region_handoff_tests.log`. Test-owned Git staging and reports are cleaned by the
existing fixture teardown. The real Task Manager source remains unchanged.

## Next boundary

The human-approval specification is [REGION_GENERATION_APPROVAL.md](REGION_GENERATION_APPROVAL.md).
The distinct native branch is implemented in [REGION_GENERATION.md](REGION_GENERATION.md). It uses
separately reviewed live authority, actual model/API identity and generation
readiness; mock dependency evidence/grants cannot be upgraded into it. Keep this
tested mock path for regressions. Before any real request, freeze a fresh task
scope using the explicit same-process/fresh-ID rules and obtain separate approval.
No additional benchmark campaign or generated-code execution is proposed.
