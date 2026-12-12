# Coding completeness: evidence and proposed comparison

Status: offline preparation only. No generation or candidate execution authorized.

## What failed

Preserved Task Manager responses support several distinct findings:

| Failure | Confirmed evidence | Interpretation |
|---|---|---|
| Nonexistent targets | Pending-list string replacement used a four-space `if`; source has an eight-space `elif` inside `try`. Exact match count was zero. | Target reproduction error; controller correctly rejected it. |
| Missing surrounding code | Region replacements omitted the function declaration, parser setup and existing branches; another nested `complete_task` inside its predecessor. | Region selection removes target copying, but does not ensure complete code. |
| Missing persistence | Two implementation-only responses retained the signature but changed only loaded objects and returned, without saving. Both completed normally, using one operation. | Semantic omission, not operation exhaustion or demonstrated truncation. Some other responses did include saving. |
| Incorrect tests | Responses expected failure for valid empty storage, used titles as UUIDs, referenced unavailable names, or compared persisted state with the original incomplete task. | Incorrect or incomplete test oracles; these tests were not executed. |

The existing scope-example prompt already produced a complete declaration in one
trial while still omitting saving. Generic examples alone are not an established
solution. Historical selected regions supplied ranges alongside whole-file arrays;
counting lines and retaining surrounding setup adds avoidable presentation work.
Whether that caused the model errors remains unproved. Historical comments and
generic test-authoring instructions also added context noise. We cannot attribute
failures to these factors, thinking settings, or the model alone from saved traces.
Strict rejection and atomic staging behaved as intended in the reviewed cases.

Evidence: retained `task_manager_*_live_result.json` reports under
`evaluations/runs/`; the offline `coding_presentation_evidence.json` and
`coding_context_final_audit.json` index exact responses, source hashes and findings.
Historical evidence was not edited or replayed as actions.

## Small opt-in change

`presentation="function-focused-v1"` adds the source-derived complete signature
and selected original lines beside each region, plus a whole-function instruction.
Only exact, undecorated module-level function regions are supported; other shapes
fail closed. No solution, missing definition, indentation or replacement is repaired.
The existing version 3 response schema, authorization, atomic staging and six-operation
ceiling remain unchanged. Legacy presentation remains the default. Request rebuilding
binds the selected presentation before dispatch; changing it invalidates confirmation.

## Model decision

Read-only Ollama tags/show checks confirmed these installed Q4_K_M models:

| Model | Parameters | Stored size | Advertised capabilities |
|---|---:|---:|---|
| qwen3:4b | 4.0B | 2.33 GiB | completion, tools, thinking |
| qwen2.5-coder:3b-instruct-q4_K_M | 3.1B | 1.80 GiB | completion, tools, insert |
| qwen2.5-coder:7b-instruct-q4_K_M | 7.6B | 4.36 GiB | completion, tools, insert |

Step 36 native-tool results were 0/2 for every model. Step 38B structured static
results were 2/2 for Qwen3 and 1/2 for each coder. On the single preserved
normalize_tags candidate per model, Step 41 functional results were 12/12 versus
7/12 for each coder. These are small, task-dependent samples, not a model ranking.
Keep Qwen3 provisionally. Coder 7B deserves a conditional implementation-only
follow-up if focused Qwen3 remains incomplete; historical memory samples indicate
partial offload, so it is not a free performance upgrade. No default changed,
model downloaded, model loaded or generation requested during this investigation.

## Proposed approval: four requests, no execution

Frozen exact payloads and source identities: `evaluations/coding_context_plan.json`.
Independent acceptance: `evaluations/coding_context_acceptance.json`.

1. Task Manager pending-list CLI, legacy presentation.
2. New consecutive-run encoder, function-focused presentation.
3. Same Task Manager task, function-focused presentation.
4. Same encoder task, legacy presentation.

The Task Manager fixture is a fresh disposable repository copied from starting Git
blobs, not the delivered pending solution. Only main.py's complete main function
may change; implemented storage.py is read-only. Requirements include pending-only
listing, unchanged normal listing/add/complete/errors, no listing writes, and empty
storage success. The new encoder may modify only runs.py's encode_runs function:
produce consecutive [value,count] lists, preserving order/input and returning fresh
lists. Its six independent vectors cover empty/singleton/repeated/separated runs,
zero and negative values. No implementation or expected-vector answers are supplied.

Each pair has identical task text, bytes, permissions, schema, model and settings.
Only the function cards and scope paragraph differ. Context is smaller than some
historical trials, so comparisons to history are descriptive, not causal.
Requests contain 2,599–8,885 message characters; token counts are not yet measured.
Qwen3 uses bounded-direct (think=false, output cap 4,096), temperature zero,
context 8,192, HTTP timeout 180 seconds and six operations. The HTTP timeout is not
a demonstrated total wall-clock deadline. Maximum four responses/16,384 output
tokens; serialized readiness checks, no retries or corrective generation.

Record full requests/responses, hashes, operations, applicability, diffs, syntax and
compilation-without-execution, requirement observations, Ollama timing/token/completion
metadata and available RAM/commit snapshots. Nonstreaming does not measure first-token
latency. Resource snapshots are not peak measurements. Static acceptance does not
prove functionality. Test authorship is deliberately separate from implementation.

Stop on mandatory resource, identity, source-integrity, transport, completion or cleanup
failure; preserve partial evidence, never restart automatically. Ordinary rejected
proposals/static failures remain results. Sources are never applied. No Docker candidate
jobs are included. Later functional execution requires preserved candidate hashes,
policy compatibility review, fresh security checks and separate approval; the new
encoder is not currently registered with the Docker worker.

Plan SHA256: `025f0b38a98879784fc79171720fc5171abe0b6629bc269db471cca18619a1f7`.
Acceptance SHA256: `7eb628c77d24a0f30b6ea954e7ce524050ceae670856539d065aedfc3991497c`.

## Actual verification

54/54 focused tests passed across region request, generation, transport and handoff,
including five new tests for full signatures, unsupported selections, invalid modes,
mocked two-file generation and post-confirmation mutation rejection. Resource readiness
passed before the serialized run. This was not a full regression run. The offline audit
confirmed paired request invariants, clean new fixtures, unchanged delivered project
states and empty temporary Git staging. All preparation handles were cancelled.
No candidate code, generated tests or live generation ran.

Next decision: approve the four generation-only requests, or revise the question first.
After results, prioritize the observed implementation defect; do not expand benchmarking
or execution infrastructure without a concrete need. Four samples cannot establish
repeatable reliability or isolate every possible cause.
