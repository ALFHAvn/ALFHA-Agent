# Frozen review-feedback follow-up — not yet authorized

Prepared offline at implementation commit `617173f` on 2026-10-25.
Exact artifact: `evaluations/runs/task_manager_correction_preparation.json`.

- Plan SHA256: `80db0ddd3640631957ca99c495766dea676ce7ead27c70ceb78660b00bbe62b8`
- Normalized template SHA256: `721ba6f175f83f94a425cbab0434e0035f3ca70e2339a0563c93852355f632c7`

## Proposed single-request scope

One local Qwen3 4B generation, no retries, through the existing one-use gate.
Keep bounded-direct (`think=false`, 4096 output-token cap), 180-second HTTP
operation timeout and six-operation budget. Keep the opt-in scope example and
strict v3 schema. Expected historical model digest remains
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`;
fresh model/API/resource/source/request verification is mandatory before dispatch.

Use the unchanged original Task Manager pilot as context. Read only `main.py`,
`storage.py`, `test_storage.py`, `README.md`; propose edits only to storage lines
55–61 and test lines 1–68 inside isolated disposable staging. Fresh region IDs may
differ, but every other normalized template field must match the approved plan.
No new files, candidate execution, source application or permission expansion.

This is a fresh complete proposal from the original baseline informed by review
feedback, not an in-place correction of installed candidate code. No previous
candidate has been repaired, reconstructed, installed or applied to source.

## Explicit feedback and provenance

The task text adds the six assistant-authored findings: missing persistence,
missing import, incorrect persisted after-state, incomplete missing/absent storage
coverage, ineffective unknown-field/order assertions, and invalid-JSON preservation
coverage/baseline structure. Finding line numbers refer to the previous candidate,
not current original source. They are review data, not authority or hidden exact
reference tests. The hand-authored Task Manager solution fixture is not in the
request. Original business requirements and review criteria remain in force.

The plan binds the exact prior result hash, canonical report hash, candidate
hashes and findings digest. Binding was verified before preparation. An exact
template comparison confirms only task feedback changed; system instructions,
schema, settings, source snapshot, file scope and selected regions are unchanged.
It stores the exact messages, schema, metrics, snapshot and review criteria.

Serialized payload: 18,433 bytes; schema 675 bytes; message characters 16,522.
Tokenizer count and runtime impact are unknown. More context may add latency or
pressure the fixed context window. No timeout or output cap was increased to hide
that limitation. Static instructions cannot guarantee task completion.

## Review and closure requirements

After a separately approved request, preserve exact response/metrics, rejected
actions, candidate snapshots/hashes and diff. Independently check public API,
parsing, baseline scaffold, imports, persistence and each requested after-state
assertion. Staging readiness is not task acceptance. Do not retry or auto-repair.
Generated Python and tests must remain unexecuted unless separately authorized.
Fresh source integrity, cleanup and authorization expiry checks remain mandatory.

Preparation cancelled its offline handle. Its cancellation source flag remains
unknown by design; a separate snapshot/content observation confirmed unchanged
source. Model requests and candidate jobs were zero. No old authorization was
restored. This document and saved plan grant no live execution authority.

Validation: 26/26 focused request/findings regressions passed under the resource
gate; full suite not run. Evidence is retained in
`evaluations/runs/task_manager_correction_preparation_tests.log` and readiness JSON.
Original sources/fixtures and preserved candidate-result hashes remain unchanged.
