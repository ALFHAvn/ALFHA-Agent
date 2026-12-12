# Mock-only selected-region coordinator

`alfha/region_coordinator.py` processes supplied response dictionaries. It has no
transport, client, callback, CLI or live-generation permit. Do not route real
Ollama responses through it and report them as mock work. Defaults are unchanged.

## Lifecycle

`prepare_mock_coordinator(handle, generation_profile=...)` binds a fresh offline
handle to request data. `view()` returns copied data, not authority.
`run(response_dict, expected_payload_sha256=..., mocked_dependencies=...)` is
one-use: a call consumes it before preflight, including failed readiness/digest
checks. There is no loading, resume, retry or automatic correction.

Dependency evidence must explicitly be mocked, ready and for the same model.
No actual API/model availability query is performed or claimed. Real memory and
workload checks use the regression profile for this offline processing, never as
generation readiness. A future live route must use generation thresholds and
real dependency evidence.

The coordinator checks request identity, performs fresh guarded source observation,
validates supplied output/completion, releases its processing guard, then calls
the offline adapter. That adapter reacquires its guard and rechecks readiness and
source. Handoff failures end the task; no public skip-lock option is added.

Responses must be bounded serializable UTF-8 dictionaries naming the same model
and an assistant message. Native calls, empty/oversize text, invalid thinking
metadata, missing completion, length stops and malformed v3 JSON fail closed.
The region route requires done=true/reason=stop even for standard-profile fixtures;
historical standard behavior elsewhere is unchanged. Bounded counter/thinking
checks are reused. The existing resolver retains full schema, ID, authorization,
exact-match, no-op, size and six-operation validation.

Explicit mock_failure values timeout/interrupted/transport_error simulate failure
with no response, server, client or sleep. Actual control-path KeyboardInterrupt
is also recorded. None of this verifies real transport cancellation or timing.

Results distinguish model_requests=0, mock_attempts, mock_responses_consumed and
transport_instantiated=false. Supplied duration/token metrics are labeled fixture
data; model response time/TTFT remain null. Local mock workflow time is not model
latency. Staging readiness is not functionality or model success. Live generation,
candidate execution and source application remain unauthorized.

## Evidence and failure handling

Events checkpoint under mock_coordination in the owned adapter report, reusing
identity/link/digest and atomic-write guards. Child evidence is not relabeled;
its model count stays zero and its exact proposal/diff/snapshots remain retained.
Results reference the child report rather than recursively duplicating it.

Failure domains separate resource/source infrastructure, mocked dependencies,
request identity, completion, response/tool schema, staging safety, static/proposal
validation and checkpoint persistence. Upstream failure cancels an unused child.
Expiry is recorded on failure; persistence errors propagate instead of claiming a
durable success. Previous checkpoint and same-user trust limitations still apply.
Saved JSON cannot construct a coordinator or restore authority.

## Actual verification

Initial run: 13/13 coordinator tests passed in 118.239 seconds. After refinements,
11/11 follow-up tests passed in 47.569 seconds: four coordinator cases (including
two newly added cases) and seven request-builder compatibility cases. These runs
overlap, not a unique 24-test suite. The current coordinator's 15 cases were all
exercised across these runs. No full regression suite was run.

Real disposable Git and supplied fixtures cover completion gates, no-client or
callable acceptance, request/source/resource failures, simulated transport errors,
invalid regions, non-nested guards, handoff changes, checkpoint failures, Unicode,
actual interruption and one-use concurrency. Proposed Python/tests never execute.

Evidence: `evaluations/runs/region_coordinator_readiness.json`,
`region_coordinator_tests.log`, `region_coordinator_followup_readiness.json` and
`region_coordinator_followup_tests.log`. Real loopback transport, SDK cancellation
and client cleanup remain unverified. Next review a minimal transport and test it
with mock HTTP before seeking approval for one fresh coding attempt.
