# Task Manager stats: approved attempt rejected before staging

The one approved request from **09683b8** completed, but no edit was staged.
Authorization expired. This document's frozen scope is historical, not approval
to repeat it. See the actual outcome below.

This is a useful CLI integration task, not another summary prompt comparison.
The preserved summary helper passed its eight fixed functional vectors, but no
model has implemented or executed this new command. No approved candidate is
seeded into the fixture and no existing source project is modified.

## Exact proposed task

Add `--file PATH stats` to the existing CLI. Register `stats` on the command
subparsers, read `args.file` with the existing loader, count all/pending/completed
records, print exactly `Total: N`, `Pending: N`, `Completed: N` on separate lines
with a final newline, and return 0. For absent/empty storage print zeros without
creating storage. Preserve existing error handling and return 2 on loader errors.
Preserve add/list/complete parser arguments, output, returns and behavior.

For flags `[False, True, False]` the exact output is:

```text
Total: 3
Pending: 2
Completed: 1
```

Existing storage completion is intentionally unfinished in this trusted baseline;
fixing it is not part of this task. Do not confuse preserving that baseline with
delivering a complete Task Manager application.

Exact user message: stats_task.json (local archive).
Independent requirements: [stats_acceptance.json](stats_acceptance.json).
They distinguish valid/applicable edits, parsing/compilation, static implementation
completeness, and later functional behavior. A changed, compilable function alone
is not completion. Check command registration and dispatch, selected-path loading,
all three actual computations, exact formatting, and preservation separately.

## Proposed one-request scope

- Model: installed `qwen2.5-coder:3b-instruct-q4_K_M`, identity
  `f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225`.
  One pure-function result motivates this explicit transfer trial, not a default
  switch or a claim of superiority. Default remains Qwen3 4B.
- One bounded-direct generation response, think=false, output cap 4096,
  context 8192, temperature 0, HTTP timeout 180 seconds. No corrective request,
  second planning call, automatic repair, fallback or retry.
- Existing function-focused presentation and opt-in six-field implementation
  checklist. Plan text remains untrusted; grading requirements are independent.
- Strict version 3 region proposal; at most six operations. Only the complete
  `main(argv=None)` function, main.py lines 8–33, may change in isolated staging.
  Fresh verified IDs may represent this exact region without expanding it.
- Read main.py, storage.py and README.md only. Storage and README are read-only.
  No new files, imports, helper functions, dependencies, tests or unrelated options.
- New disposable source: workspace/task-manager-stats-pilot, initial commit
  `f1867827478fc22c156d9db9ab2e497954549f91`. Trusted original main/storage copies
  come from tracked pilots/task_manager files, with LF in the new fixture.
  Existing pilot trees and historical evidence remain unchanged.

Frozen plan: evaluations/task_manager_stats_plan.json, SHA-256
`31f15ba704319d76ae440eba95c6c0bfe21d72237c11e01ef9815a8c9812f9a5`.
It contains exact messages, JSON schema, settings, region/source identities and
independent acceptance hash. All authorization fields are false.

Use the existing single `python -B -m coding_review` entry point from the ALFHA
project root with this task, model, plan/hash and model digest. It performs
same-process root/PID/Temp verification and fresh confirmation, plus source/model
identity and 4 GiB RAM / 10 GiB commit readiness checks. No separate manual verifier.
Frozen arguments are retained in evaluations/runs/task_manager_stats_preparation.json.

## Validation and boundaries

The no-generation preview passed with transport and model API access blocked by
mocks. It consumed no model request, discarded staging and preserved all source
snapshots. Deterministic tests verify exact function scope, read-only storage,
checklist/schema limits, and no-op rejection without source changes. Initial test
fixtures accidentally used Windows CRLF; explicit LF fixture bytes corrected that
test-only setup without weakening validation. Existing controller code is unchanged.
The corrected full request/inventory run passed **26/26 tests**; no full regression
suite was run. The two initial fixture tests errored before model use or staging
edits; their LF correction was verified by the focused five-check run and then the
full request/inventory run. No generated implementation has been tested.

After any separately approved attempt, preserve exact response, proposed plan,
edits/rejections, diff, candidate hashes, completion metadata and response timing.
Independently inspect each static requirement and source preservation, including
whether the candidate actually calculates and prints all values. No generated
Python or tests execute during the generation-only attempt.

Future functional checks are data only: five exact numeric-output cases (absent,
empty, pending, completed, mixed/nested metadata), original command preservation
and loader errors. Exact retained candidate and policy compatibility must first be
reviewed, and any Docker execution needs separate approval and eleven fresh probes.
No execution profile, Python subset or filesystem permission is expanded here.
The new command is not functionally validated by this preparation.

The single generation-only approval has been consumed. No retry, candidate
execution, tests, source application or default-model change is authorized.

## Actual result of the approved attempt

Exactly one native Coder3B request returned in **20.188 seconds**. Ollama reported
2456 prompt tokens, 1045 output tokens, 8.981 seconds loading, 0.725 seconds prompt
processing and 10.272 seconds generation. Completion was done=true/reason=stop;
no thinking content was reported and output stayed below the 4096-token cap.
Time to first token was not observable for the fixed non-streaming request.

The response was valid JSON with one authorized-region operation, but the operation
was rejected atomically: one new_lines element (zero-based index 31) contained two
actual LF characters inside an f-string. JSON decoding of the preserved content
reproduces these exact characters; no controller repair or string normalization
occurred. This is distinct from the earlier literal-backslash-n target mismatches.
Exact proposed function text, joined only for inspection, fails AST parsing with
an unterminated f-string at function-relative line 32. It was never compiled or
executed. No full-module candidate snapshot is claimed for a rejected proposal.

| Requirement | Independent observation |
| --- | --- |
| Valid JSON / valid region proposal | JSON valid; line-array contract failed |
| Authorized applicable staged edit | Correct region proposed; zero edits staged |
| Registration | stats subparser present in rejected text |
| Correct file and counts | load_tasks(args.file), len, pending sum and completed subtraction proposed; unexecuted |
| Global --file preservation | Violated in text: an additional --file registration on stats |
| Existing command preservation | Violated in text: added root positional command with required=True and choices excluding stats |
| Exact stdout and runtime behavior | Unverified; proposed function does not parse |
| Complete task | Failed; no deliverable diff or staged candidate |

The model checklist again named only replace_region as the required operation,
despite the concrete task instructions. Checklist claims are not verification.
These formatting and integration defects are model-output failures; mandatory
resource, model-identity, same-context request and source checks passed. There was
no recorded infrastructure or security failure. Budget charged **1/6**, accepted
edits **0**, combined diff empty. No unauthorized filename was proposed.

All original pilot and new fixture snapshots are unchanged; staging is empty.
The one-use generation grant and native transport expired. No candidate, tests,
Docker jobs or probes ran, and the default model remains Qwen3 4B. Post-run
readiness passed and **22/22 focused protocol/scope/inventory regressions passed**;
the full regression suite was not run.

Evidence is retained under evaluations/runs/: task_manager_stats_live_result.json,
task_manager_stats_native_report.json, task_manager_stats_response_content.json.txt,
task_manager_stats_unapplied_proposed_function.txt,
task_manager_stats_independent_assessment.json, task_manager_stats_live_console.log
and task_manager_stats_post_regression.json. The original task, plan and acceptance
remain unchanged. Proposed-function hashes identify rejected text, not applied code.

Next decision: stop Coder3B CLI trials. The earlier pure-function success does not
transfer automatically to parser integration. No new prompt trial or execution
profile is prepared. Review existing task-presentation/schema evidence offline
before choosing further work; do not hand-repair this into an independent success.

## Offline trace and actionable diagnostic

The retained raw message decodes normally: array entry 31 has two actual LF
characters and zero literal backslash-n sequences. The supplied schema pattern
accepts ordinary Python declaration/return lines and rejects this decoded entry.
Thus the schema was not sufficient to guarantee a compliant output in this run.
Why the running model/server did not honor it is unverified; no new generation or
server experiment was sent. The controller/SDK path contains no source-unescaping
or repair step. Local Python312 argparse.py also explicitly rejects `required`
on positional arguments, confirming an additional defect in the proposed root
argument without executing a parser or candidate.

The existing line validator now reports `invalid_line_array`, field/index and
actual LF/CR counts; the region resolver attaches filename/ID/source range. Its
SafetyError-compatible exception preserves atomic rejection and existing budgets.
No schema, prompt, historical plan, model default or acceptance rule was changed.
JSON decoding and literal-backslash preservation tests cover both rejected and
accepted representations; a mixed batch proves the earlier valid edit remains
unapplied when another region has bad lines. No repair/retry authority is added.
Trace evidence: evaluations/runs/task_manager_stats_offline_trace.json.
After readiness passed, **77/77 focused protocol, region, atomic-staging and
inventory tests passed** in the normal Windows context. An earlier restricted
runner subset had four Git-fixture setup permission errors, not assertion failures;
that context limitation remains. The full suite was not run. These are trusted
mock/fixture tests, not another candidate run or improved model-performance result.
