# One-use live region review API

`region_generation.LiveRegionReview` adds an explicitly confirmed, single local
Qwen3 text request followed by isolated review. There is no new CLI, persistent
enable switch, source application or candidate execution route. Ordinary region
CLI remains offline; existing interactive/default model settings are unchanged.
No live request was made while implementing/testing this milestone.

## Control boundary

Construct the API from a fresh guarded OfflineRegionReview handle, an explicit
generation profile and expected installed-model SHA-256 digest. Construction and
preview do not contact Ollama or create a grant. Preview displays the task, exact
regions/scope, complete prepared request, model identity, limits and wire digest.

`prompt()` requires exactly `generate-one PAYLOAD_DIGEST` or cancel. It never
reads an approved boolean from a file. A distinct process-local live grant binds
the handle, payload and model/template evidence, is claimed once before preflight,
and expires on all outcomes. The 60-second dispatch deadline is rechecked at POST.
Mock grants and test-backend grants cannot enable native networking. A Python
private object is not authenticated human identity or protection against arbitrary
same-user control code; untrusted model output is data and cannot call these APIs.

After confirmation, the generation guard checks actual memory readiness, the
bounded read-only Ollama metadata preflight with Docker disabled (no code runs),
the expected tag's installed digest, fresh guarded source state and unchanged
payload/template. It rechecks memory immediately before dispatch. Model digest is
an observed registry identity, not an exclusive lock against registry mutation.
Any missing or mismatched evidence stops the attempt without retry.

The transport permits one fixed loopback POST only under the distinct claimed
live grant. It retains the tested no-proxy/redirect behavior, credential stripping,
bounded identity responses, fixed options and client-finally closure. No grant or
mock transport means no native client. The HTTP timeout stays 180 seconds, an
operation timeout rather than a proven total wall deadline.

The pure validator `alfha.region_response.validate_region_response` is shared with the mock coordinator.
It requires explicit done=true/stop, same model/assistant metadata, bounded UTF-8
content, no native tools, bounded-profile compliance and complete v3 JSON. Invalid
source semantics remain a static/manual review issue. A stop marker does not make
an unfinished source line correct. The unchanged response is handed to the existing
offline adapter after releasing the generation guard; that adapter reacquires its
own guard, checks source again and enforces atomic exact authorized replacements.

Parent evidence records native request attempts separately from mock HTTP calls,
raw response, returned metrics/provenance, measured response/workflow duration,
unknown TTFT, errors and actual source/cleanup results. Parsed response is preserved
even if client closure fails; invalid UTF-8 metadata can be retained as escaped
diagnostic JSON without staging it. Checkpoint errors propagate. Child model count
stays zero; raw output is never passed through the mock-only coordinator as if it
were a fixture. Unknown server cancellation remains unknown; no model unload,
service change, retry or generated-test run is automatic.

## Chat approval and fresh IDs

`template()` returns stable **data only**, with session IDs replaced by deterministic
labels in the schema/context. All task/source/snapshot/hash/range, prompt/settings,
model identity and limits remain bound. Its fingerprint is not a grant. Fresh IDs
produce a different wire digest, which runtime preview/confirmation must record.
No string substitution is applied to source text.

Approval in this chat may explicitly permit one matching task template with fresh
IDs. The trusted caller must recreate/verify that entire fingerprint, record the
actual runtime wire digest and act on the current human instruction. A saved plan
alone grants nothing. Otherwise retain the same live preview through confirmation
or obtain fresh approval; do not silently reuse an expired request.

## Actual verification

Main focused run: 43/43 passed in 184.650 seconds (11 live-route cases using mock
HTTP, 12 SDK transport cases, 15 mock coordinator cases after shared validation
extraction, five mock-grant cases). Final targeted run: 3/3 passed in 17.345 seconds
after response-retention refinement, including a new native-branch case whose
socket factory explicitly returns MockTransport. Counts overlap; not a full suite.

The native-branch unit counter intentionally advances under an injected mock
socket backend to test accounting. It is not a real model request or benchmark.
All model/API responses are fixtures; actual socket backend creation is blocked
unless explicitly replaced by that mock in the test. Proposed Python/tests never
execute. Cases include source/model/resource mismatch, expiry, metadata/Unicode
failure, closure/timeout/checkpoint failure, one-use behavior, template stability
and non-nested staging guards. No production-native transport call occurred.
An additional eight existing mock-handoff compatibility tests passed in 55.202
seconds after the live/mock grant separation. These are focused runs, not a
newly claimed full-suite total.

Evidence: `evaluations/runs/region_generation_tests.log`,
`region_generation_final_tests.log` and their readiness JSON files. Existing
Docker/source-application policies and historical candidates stay unchanged.
Mock-handoff evidence is in `region_generation_mock_compat_tests.log` and its
readiness JSON under the same ignored directory.

## Prepared Task Manager request — subsequently approved and consumed

Plan: `evaluations/runs/task_manager_region_live_preparation.json`.
SHA-256: `de2d7e71610d48fd25236af81521d002fa0e5b7814cb8725a6701220d9371d22`.
Template SHA-256: `f1fe67d097781c97379d74a76a7607715f87fe8bdebd5b1a52f26a08b505266f`.

One Qwen3 4B bounded-direct request, think=false, output cap 4,096, timeout 180,
six operations and zero retries. Original task/acceptance and file permissions
are unchanged. Selected targets are storage.py line 61 and test_storage.py lines
1–68 (whole file); main.py and README.md are read-only. No generated-code/test
execution or source application is proposed. Fresh IDs are explicitly permitted
within the identical template; actual wire hash must be retained independently.

Read-only model metadata matched expected digest
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
Generation readiness was observed sufficient (about 5.94 GiB available RAM,
12.30 GiB commit headroom); it is not sustained proof and must pass again at run.
Source/fixture hashes matched; inspection staging was discarded; preparation's
handle was cancelled, with no grant created or request dispatched. The normalized
template payload is 14,362 bytes; runtime IDs alter wire size slightly. No token
or latency improvement is inferred. Baseline's earlier six trusted test passes
remain separate; they were not rerun during preparation.

Further evidence: `task_manager_region_live_preparation_dependencies.json`,
`task_manager_region_live_preparation_readiness.json` and
`task_manager_region_live_generation_readiness.json` under evaluations/runs.
Request fresh explicit approval for this one generation attempt before execution.
The owner subsequently granted that approval and the single attempt ran. It
returned valid v3 JSON and staged 2/6 authorized edits, avoiding the prior matching
failure, but failed static/implementation requirements: nested function with no
persistence and an invalid replacement test module deleting its baseline harness.
See [TASK_MANAGER_PILOT.md](../pilots/TASK_MANAGER_PILOT.md) for exact results/evidence. The grant is expired; this
saved preparation cannot be replayed. Thirty-nine focused post-run regressions
passed, no generated tests/code ran, and original sources/staging were verified.
