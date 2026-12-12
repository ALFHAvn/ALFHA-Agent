# Pending-list implementation-only review packet

2026-10-26. Preparation only. No model request, draft test execution or source
application is authorized by this document or its saved packet.

## Acceptance draft

`pending_acceptance_methods.txt` is assistant-authored **data**, not Qwen3 output
or an installed test module. Its eight methods append to the unchanged six-test
baseline with existing imports/setup/guard preserved. The complete assembled text
is retained in `evaluations/runs/task_manager_pending_implementation_acceptance_draft.json`.

| New method | Checks to execute only after separate approval |
| --- | --- |
| test_pending_mixed_tasks_preserve_order_and_exact_bytes | Mixed completed/pending tasks, original order, exact title whitespace/output and JSON byte preservation |
| test_plain_list_keeps_completed_tasks_and_order | Plain list still includes completed markers in original order; no rewrite |
| test_pending_all_completed_emits_nothing | Return 0, empty output, unchanged file and no extra directory entries |
| test_pending_empty_storage_emits_nothing | Return 0 for valid whitespace-formatted empty JSON; exact bytes preserved |
| test_pending_absent_storage_creates_nothing | Return 0, empty output, file absent and temporary directory still empty |
| test_pending_malformed_json_preserves_storage | Return 2, nonempty existing error output, invalid bytes untouched |
| test_pending_invalid_shape_preserves_storage | Return 2, exact existing shape-error message, bytes untouched |
| test_pending_after_add_and_complete_preserves_existing_commands | Use actual generated ID, check add/complete output and persisted fields, then empty pending listing without rewrite |

No hardcoded UUIDs, title-as-ID assumptions, subprocesses, mocks that bypass CLI
logic, imports of new dependencies, or shared user storage. Malformed JSON error
prose is intentionally version-independent; exact message is checked for invalid
shape. Exact bytes, including deliberately noncanonical whitespace, detect a
listing that needlessly serializes storage. Directory-entry checks detect leftover
temporary files; they are not proof that no transient file ever existed.

Complete draft SHA-256:
`1972a75ea78fde7f745edba7405a457089c30109a0d4222d0c7d788eb3e9f625`.
Baseline test source SHA-256:
`40d89e899ef1c3565291d81e826ff80a902cf8e0690c49e879cf72728851f101`.

Static verification passed: AST parsing, compilation **without execution**, six
baseline tests preserved, eight appended methods, and rejection of a negative
control that changed a baseline assertion. **None of the fourteen test methods
was executed.** Their runtime validity and feature behavior are unverified; owner
review is still required. No claim that these are exhaustive or sandbox-safe.

## Exact proposed coding scope

Use `pending_implementation_plan.json` rather than the previous two-file request.
The feature behavior is unchanged, but the generation obligation is explicitly
narrowed: implementation only, **main.py lines 8–33**, the complete existing
module-level main(argv) function. Tests, storage.py and README.md are read-only.
Module imports, guard and all source outside the selected region stay untouched.
No file creation/deletion, no test authoring, no source application.

The same clean disposable baseline remains at
`[local path redacted]`, commit
`c86a3d23af9c57a56f29ab50016380524f3ea7aa`. All four source snapshots match the
previous baseline. Existing test_storage.py still contains its original six tests;
the new acceptance draft is external review material, not silently installed or
inserted in model context. The prepared context includes only the four explicitly
authorized baseline files. No candidate solution is supplied to the model.

Proposed generation: exactly **one** local Qwen3 4B request through the existing
one-use region API, bounded-direct (`think=false`, 4096 output-token cap), unchanged
180-second timeout and six-operation ceiling. No retry, corrective request, fallback,
automatic indentation/target repair, code/test execution or source application.
Use existing model-digest, resource, source and payload-verification checks; stop
on mandatory failure. Fresh opaque region IDs are allowed only when verified
against the same source, range and normalized template; saved IDs grant nothing.

Frozen preparation: `evaluations/runs/task_manager_pending_implementation_preparation.json`,
SHA-256 `47bfbac0a3cdc8782ef3838b6e6b0bd6dfbc1597d805219875ec71d1fed9f28d`.
Normalized template SHA-256:
`29d3971ec7507829744fc6cbd6c7ee0f98013a809d3ed567b87def023cd92ffc`.
Plan file SHA-256:
`ee13c481d7994d3ccaf3bafd4ddc93272818d3de078acb797b3af0902c5acf48`.
The offline session was cancelled and consumed. No live authorization exists.

## Review after any separately approved attempt

Preserve exact payload/response, timings, proposal diagnostics, final source/hash
snapshots and combined diff. Check parser registration, pending exclusion/order,
exact output, original branches/signature, lack of writes and byte-identical source
outside the region. A valid region edit is not requirement satisfaction.
Confirm source identity, staging cleanup and expired one-use authorization.

Do not execute the draft tests or implementation. Existing exact-hash Docker
profiles do not authorize a changed CLI or this test module. Functional validation
would require separate review and explicit execution approval; there is no automatic
policy expansion. Static findings cannot establish functional correctness.

This is a narrower development attempt with a different interface and independent
tests, not a controlled causal comparison to the failed two-file generation. Any
successful implementation must not be described as independent model test authoring.

## Actual preparation verification

7/7 focused trusted planning regressions passed under readiness, plus the static
checks above. Log `evaluations/runs/task_manager_pending_implementation_regressions.log`;
readiness, cancellation and closure evidence share that prefix. No full-suite repeat
for this data-only preparation. Sources were unchanged and Git staging inventory
was empty. The original delivered pilot retains its intentional storage.py change;
the new baseline is clean. No production code or security policy was changed.
