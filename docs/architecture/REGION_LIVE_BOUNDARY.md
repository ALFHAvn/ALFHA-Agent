# Selected-region live adapter boundary — review and offline request builder

Status: a separately confirmed live API is implemented in [REGION_GENERATION.md](REGION_GENERATION.md),
with no active grant or persistent enable flag. Current region CLI and offline adapter
remain offline-only. No generation authorization is active. This specification
does not authorize a model request, execution or source application.

## Implemented data-only request layer

`region_request.build_region_request(handle, generation_profile=...)` requires a
fresh unconsumed OfflineRegionReview handle, with valid bound manifest/context
hashes. It returns payload data/digest, manifest digest, prompt version and request
size/profile metrics. Its authorization_granted is always false and model_requests
is zero. It has no transport, client, CLI or callback. Saved reports are not handles.

The profile is an explicit required argument. Standard options remain temperature
0/context 8192. Bounded-direct additionally requests think=false/4,096 output tokens.
Neither model defaults nor existing standard completion behavior are modified.
The model remains qwen3:4b. The payload is bounded to 65,536 serialized bytes;
oversize context fails instead of truncating source. No tokenizer/context-fit
guarantee is implied by this byte bound.

Prompt version is `selected-regions-request-1`. Context includes the authorized
source once as exact LF-split lines, the task/file scope/required files and each
region's current ID, filename and inclusive range. It omits controller source-root
and report-storage paths. Actual authorized source may itself contain local paths;
there is no blanket content-redaction or secret-detection guarantee.

Response schema requires exactly integer version=3 and nonempty changes (max six).
Each item has exactly replace_region operation, a region_id from the current enum,
and new_lines obeying existing no-embedded-CR/LF rules. Filenames/old text/hashes
are not response fields. Unique-ID and all other authorization checks remain
controller-side; schema acceptance alone is insufficient. System instructions
cover function placement, persistence and test integration without adding scope.

Request construction is not fresh source verification or approval. Source can
change after preparation; the returned marker explicitly requires reinspection
before any future generation. Copying/editing the returned data changes no live
binding and creates no authority. A future transport must compare the approved
manifest and exact payload digest again before sending.

## Required future one-request lifecycle

1. Open the guarded region review from explicit owner file/range selections. Show
   exact regions/scope, task, profile/settings, manifest/payload digests and fixed
   limits. Obtain a separate explicit one-request generation decision. An offline
   stage-offline confirmation or saved approved field cannot supply that decision.
2. Consume one process-local authorization before attempting the job's preflight.
   It expires on completion, rejection, cancellation, preflight failure, timeout,
   interruption or process exit. No report, checkpoint or copied ID can restore it.
3. Acquire the existing generation workload guard. Check native memory readiness,
   Ollama API/exact model availability, fresh guarded source/snapshot/hash evidence,
   selected-region identity, payload size and unchanged approved request. Fail
   closed before generation if anything is missing or inconsistent.
4. Persist a generating checkpoint before sending exactly one loopback request.
   Reuse supported Ollama Client settings: explicit 127.0.0.1:11434 host,
   trust_env=false, redirects disabled, stream=false and timeout 180 seconds.
   The timeout is an HTTP operation timeout, not a proven total wall deadline.
   No native tools, model-supplied options, automatic fallback or corrective request.
5. Retain raw output and transport/completion evidence before staging. Require
   done=true and done_reason=stop for the new live region route, regardless of
   profile. Do not copy the historical standard profile's permissive missing-
   metadata behavior into this new boundary. Reuse bounded-profile counter/thinking
   checks, reject length stops, native tool calls, empty/unverifiable responses and
   incomplete JSON. A stop marker still does not prove source correctness.
6. Capture load/prompt/generation durations, counts and response time where provided;
   unavailable fields remain null. TTFT is unavailable for stream=false; no
   separate thinking-token count is inferred. Empty returned thinking is not proof
   about internal reasoning. On timeout retain cancellation as unverified unless
   supported by actual evidence. Do not unload models/stop services automatically.
7. Close the client and release the generation guard before invoking the offline
   adapter. Its stage() obtains the regression resource/workload guard itself.
   Nesting these guards would fail closed. Do not add a public skip-lock or skip-
   readiness option. The handoff gap grants no permission: if another workload
   starts, staging readiness fails and the job ends without retry.
8. Forward the unchanged completed response text to the existing one-use adapter.
   Its fresh guarded snapshot/contents and exact resolver checks are mandatory.
   Only owned temporary files may change. Reject invalid batches atomically and
   preserve partial-write/failure evidence. Never normalize the response or source.
9. Verify source/cleanup evidence and save the final combined report. The coordinator
   records one model request separately from the offline child report's zero model
   requests; do not overwrite child evidence to fake transport provenance. Cancel
   an unused offline handle on any upstream failure. No automatic task retry.

## Remaining gates and scope

Source observation is not an exclusive repository lock. No source application is
proposed; real-project writes still require the separately reviewed mechanism.
No new Docker or Python execution permissions are needed for text generation and
static review. Generated tests remain unexecuted. Existing source, fixtures,
six-operation budget, controller boundaries and model defaults are preserved.

Before any live trial, add deterministic coordinator tests for one-request
consumption, resource/dependency/source failures, digest mismatch, completion
metadata gaps, native calls, malformed/oversize responses, client cleanup,
checkpoint failures, timeout/interruption and the generation-to-staging handoff.
Use mocked responses and disposable Git only. Then freeze a new single-task plan
with the actual live handle/IDs and obtain fresh explicit approval. A consumed
offline demo is never a runnable plan. Do not repeat prompt-only benchmarks.

## Actual verification in this milestone

Seven focused request-builder tests passed in 13.357 seconds using disposable Git
handles and no transport. They cover strict current-ID schema, read-only context,
controller-path omission, explicit profiles/default compatibility, deterministic
data-only construction, tampered/oversize input, replay/saved-report rejection and
fresh IDs across handles. This is not a live-interface compatibility measurement
or proof of model compliance. No full regression suite was run.

Evidence: `evaluations/runs/region_request_readiness.json` and
`region_request_tests.log`. Next safe work is the mocked one-response coordinator
and its failure tests, keeping real transport unavailable until separately reviewed.
That mock-only coordinator is now implemented; see [REGION_COORDINATOR.md](REGION_COORDINATOR.md) for its
actual coverage and remaining transport gaps. It cannot send real requests or
grant generation authority; mock fixture metrics must not be reported as model
measurements. A concrete live transport still requires separate review and tests.
The installed-SDK contract wrapper is now implemented with native networking
disabled; [REGION_TRANSPORT.md](REGION_TRANSPORT.md) records actual mock-HTTP coverage. It is not
connected to a live coordinator or an authorization mechanism.
The later [REGION_GENERATION.md](REGION_GENERATION.md) implementation connects a distinct one-use live
grant/coordinator; ordinary mock/offline paths cannot enable it. All implementation
tests use mock backends, and actual generation still requires separate approval.
