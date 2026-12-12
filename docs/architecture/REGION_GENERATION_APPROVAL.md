# One-use region generation approval — reviewed handoff specification

Status: reviewed design implemented by [REGION_GENERATION.md](REGION_GENERATION.md), with no active
authorization. Native dispatch is disabled without a distinct current live grant.
The offline region CLI, mock coordinator,
default model, source permissions and Docker restrictions are unchanged.

## Decision boundary

The owner's decision authorizes exactly one Qwen3 text-generation attempt for the
displayed task, source/snapshot, file permissions, selected regions, prompt/schema
versions, generation settings and limits. It does not authorize Python/tests,
Docker execution, real source changes, task acceptance or subsequent requests.
An offline stage-offline or audit accept_for_review decision cannot substitute.

A future explicit region-generation entrypoint should reuse the file/range intake
and preview rather than add a second source-inspection policy. Show the exact
regions, full task, file permissions, source/commit identity, manifest/payload
digests, profile/model, six-operation limit, one-request/no-retry scope and limits
before asking for `generate-one PAYLOAD_DIGEST`, or cancel. No --yes/--approve,
saved authorization flag, model response or prose proposal may skip this step.
No generation lock is held while awaiting the owner.

The acknowledgement binds a process-local, nonserializable grant to the exact
live handle, request/manifest digests and owner-confirmed scope. Its constructor
is private to trusted control code; no JSON loader, resume or API accepting
approved=true is provided. Input injection for deterministic tests is explicitly
mocked, not proof of authenticated human identity. Trusted local code remains
trusted; Python-private attributes are not a cryptographic security boundary.

## State and expiry

Proposed states: preview-only -> confirmed -> claimed -> expired. Cancel, EOF,
wrong phrase/digest, process exit or any failed preflight ends the attempt without
an HTTP request. Claim the grant once before preflight, under a lock; a failed
resource check consumes the decision and cannot be automatically retried.

Proposed dispatch window: 60 seconds from confirmation on a monotonic clock.
Check it again immediately before the single POST; never reset or extend it.
Once dispatched, only that request may finish under the existing 180-second HTTP
operation timeout. The dispatch window does not permit a second request or claim
that the HTTP timeout is a total wall deadline. Expire in finally on success,
failure, timeout or interruption. Clock tests use deterministic fake clocks.

No persistent live-enabled setting is written. An expired grant/report/ID has
only evidence value. Opening the ordinary offline CLI still cannot generate.

## Source, resources and transport handoff

After claim, acquire the generation guard and recheck native generation memory
thresholds, actual Ollama availability/model identity, source snapshot/contents,
region binding and exact approved payload. Fail closed on missing evidence.
The mock coordinator's mocked_dependencies and regression-only resource checks
must never be reused as live readiness. No software/service/security changes.

Only then may a separately reviewed native transport path accept the live grant.
It must consume its one dispatch and preserve the tested fixed endpoint, options,
credential stripping, no proxies/redirects/retries, bounded identity-encoded
response and client-finally cleanup. The model controls no transport options.
No native transport is created just to preview or reject an invalid grant.

Retain raw response/completion evidence before staging. Require done=true/stop,
no native tools, bounded valid v3 JSON and explicit bounded-profile compliance.
A stop marker is not evidence of complete or correct Python. Release the generation
guard, then let the offline adapter reacquire its guard and reverify source and
resources. A conflicting workload or handoff source change aborts; do not add a
skip-guard switch. Generation permission never authorizes source application.

Timeout, over-limit output or unverified client closure stops the job. Record
actual available evidence; do not fabricate a complete response or successful
server cancellation. Client closure does not prove Ollama stopped inference.
Do not automatically retry, unload models or terminate unrelated processes.

## Saved plans versus live state

Current region IDs contain fresh session identity. A saved plan alone cannot
recreate the live handle, and a request with newly minted IDs has a new payload
digest. Do not silently call it the identical approved wire request.

Preferred everyday flow: retain the preview handle in the same foreground CLI
process until the owner confirms its displayed digest. Recheck everything after
confirmation. Do not leave a background pending Python preview while running
other ALFHA workloads: existing process-readiness guards can correctly reject
that concurrency. Cancel unused previews rather than bypass those checks.

For approval through this chat, choose one explicit approach before the trial:

- Keep the same preview process alive for this one decision, without any active
  generation authority before confirmation; or
- Ask approval for a fixed task template that **explicitly permits fresh region
  IDs**. Bind source snapshot/hash/ranges, task, scope, complete prompt/settings
  and schema version. Only nonce/ID substitutions may vary. The trusted caller
  verifies that template, displays/records the actual new wire digest, and acts
  on the current human instruction. Do not obtain authority from the saved file.

If neither approach was approved, stop and request fresh approval for the actual
new request. Old Task Manager approvals and mock previews are expired. A saved
approved field or an inference that the owner once wanted the feature is insufficient.

## Evidence and remaining implementation gate

Record the confirmation's origin/scope/time, current manifest/payload/template
digests, grant claim/expiry and dispatch outcome. Never store a resumable permit.
Keep real model requests separate from mock HTTP calls and the offline child's
zero model requests. Record returned metrics with provenance, static task outcome,
unknown functional correctness, exact diffs/candidates and source/cleanup evidence.
No proposal or approval record claims a human's authenticated identity.

Before enabling native v3, implement/test the actual grant and coordinator with
mock HTTP: wrong/cross-handle digest, cancellation/EOF, expiry, concurrent claims,
preflight failures, stale source, mismatched template/IDs, checkpoint failure,
single dispatch, metadata rejection, client closure and staging handoff failure.
Reuse existing validation rather than copy a second protocol. Keep the current
native-disabled transport gate until those tests and the concrete path are reviewed.

The initial design-review milestone only inspected code and documented decisions; no tests, model
requests, proposed-code execution or system changes occurred. Whitespace and
documentation links were checked. The prior transport test results remain separate.
Next implement the one-use handoff against mock HTTP, then prepare exactly one
fresh Task Manager request for separate approval if the concrete review passes.
The [mock-HTTP implementation](REGION_HANDOFF.md) now verifies binding, expiry,
POST-boundary rechecks and guarded handoff. Its grants cannot enable native
networking; the actual live-authority branch remains separately gated work.
That separate branch is now implemented and mock-tested in [REGION_GENERATION.md](REGION_GENERATION.md).
No grant is active and no model generation occurred during implementation.
