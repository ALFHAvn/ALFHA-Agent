# Bounded stats return correction: unchanged candidate

**Actual outcome:** the single approved request from 3786782 repeated both old
function replacements exactly. The required registration return is still missing.
Independent static task/correction acceptance failed. Authorization expired and no
candidate code executed. The preparation below is historical scope, not permission
for another request.

The preceding Qwen3 attempt produced two applicable compilable hooks, but
register_stats(commands) omitted the required subparser return. This preparation
asks whether one explicit diagnostic can correct that concrete omission. No live
request, candidate execution, source application or automatic retry is authorized.

## Preserved evidence and source distinction

Previous native report: evaluations/runs/stats_owned_native_report.json, SHA-256
`ce76614ae159bf56f15b01719b38fecefc7da447c5bae7c2539bf6333ca02495`.
Its exact snapshots, raw response and diff remain unchanged. Current project files
are still the original unimplemented scaffolding. Neither previous function has
been installed in the source project or executed. The output hook only passed
static inspection; it has no functional result.

The new request repeats the original requirements and appends this diagnostic:

> register_stats(commands) calls commands.add_parser but contains no return
> statement. The original API requirement is to return the newly created
> subparser, not None, commands, a status code or the registration method itself.

It requires an actual code correction, one stats registration, and preservation of
the prior help text. The exact previous replacement lines are reference content in
the user message. Expired region IDs are omitted; only fresh source-verified IDs
may be used. The model is explicitly told the old edits were never applied.

## Exact scope and unchanged acceptance

Model: default Qwen3 4B, unchanged expected digest
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
Exactly one bounded-direct response: think=false, output cap4096, context8192,
temperature0, HTTP timeout180 seconds, six-operation ceiling, no corrective loop,
fallback, automatic repair or retry. Existing same-process coding_review launch
and fresh confirmation/resource/model/source/request verification remain mandatory.

Source and permissions are unchanged from the owned-hook task:

- stats_commands.py lines4–5: complete register_stats function may be replaced to
  return its created subparser, preserving the prior command name/help behavior.
- stats_output.py lines4–5: restage the exact previous replacement. Its complete
  retained module must keep SHA-256
  `486fd408ae1ac031f81ef416a3abf436a7d18663c2e84d9e71203ed88a95b20c`.
- main.py, storage.py, README.md and both reference files remain read-only.

Both regions need staging because current source contains two stubs. Output-file
modify permission permits that exact restaging, not a new output implementation.
Only registration return behavior may change relative to the prior proposed code.
The extra hash-preservation check is independent review, not a claim that the
generic structural validator understands all task semantics.

Original acceptance file stats_owned_acceptance.json and its hash remain unchanged;
the same counts, formatting, input preservation, source boundaries, error handling
and original-command requirements apply. Parsing, compilation without execution,
applicability and complete API/task compliance must be reported separately.
No API requirement is waived because the current trusted main ignores the return.

Frozen task: stats_owned_feedback_task.json (local archive).
Frozen plan: evaluations/task_manager_stats_owned_feedback_plan.json, SHA-256
`abbb73872260d9f3be8cfb957bec03a4af13a6eae1698a5a012debafa56d377b`.
It binds the previous report/plan and output hash. All authorization fields remain
false. The system prompt, schema, model, settings, source and file/range permissions
match the previous task; the user message supplies the new feedback/reference.

## Actual offline verification

**30/30 focused tests passed** after resource readiness passed. Trusted mocked
correction text staged only in disposable Git, retained the output hash, and
preserved original sources. Repeating the old response remained structurally
reviewable but still had no registration return; that is not task completion.
Tests checked unchanged scope, acceptance, system message and schema. Existing
embedded-newline rejection tests also passed. No candidate or mock function was
invoked. These are development tests, not model success or functional evidence.

The no-generation preview passed with transport/API calls blocked by mocks.
Staging was discarded and source/protected-project snapshots were unchanged.
Evidence: evaluations/runs/stats_owned_feedback_preparation.json and
stats_owned_feedback_preview.log. The full regression suite was not run.

If separately approved, run only one request, preserve response/snapshots/diff,
check the required return and exact output preservation independently, and expire
authorization on completion or abort. Do not hand-repair a model failure or execute
the code. Any resulting success is reviewer-guided correction of model-generated
hooks in trusted scaffold, not independent one-shot CLI development or proof of
general correction reliability. Functional execution/delivery need separate review.

The one generation-only approval was consumed; no further request is authorized.

## Approved result: exact duplicate, correction failed

One fresh native Qwen3 request completed in **14.718 seconds**. Ollama reported
3449 prompt tokens and 304 output tokens, load9.084s, prompt1.225s, generation4.256s,
done=true/reason=stop and no thinking content. Output was below the 4096-token cap;
no truncation was reported. First-token timing is unavailable for stream=false.

The verified new task contained the precise no-return diagnostic and prior
unapplied reference. The native API response had a new timestamp; the returned
function lines nevertheless match the previous response byte-for-byte after
mapping fresh IDs to filenames. All seven candidate file hashes match the prior
candidate. This was not controller reuse of an old result. Internal reasons for
repetition, including possible reference anchoring, remain unverified.

| Check | Actual result |
| --- | --- |
| JSON / newline arrays / applicability | Passed; two authorized edits staged |
| Operation use | 2/6; no retry |
| Parsing and compilation without execution | Passed |
| Required new-subparser return | Failed: register_stats still contains zero return statements |
| Exact output-hook preservation | Passed: original candidate hash retained |
| Independent complete task/correction | Failed |
| Functional behavior | Not tested; no candidate/parser/CLI calls |

Registration candidate remains
`053d3263fb4b2a0034911a5414dbaba912ed88fbdfbccdc3f30886c6dfef9f10`;
output candidate remains
`486fd408ae1ac031f81ef416a3abf436a7d18663c2e84d9e71203ed88a95b20c`.
Generic structural readiness was true because both original stubs were replaced;
it cannot stand in for correction of the prior proposal or API acceptance.

Evidence: evaluations/runs/stats_owned_feedback_native_report.json, SHA-256
`a2ebb95aacf06748e2c4278c2036cf8ca1badde7002bd2ee8893bd9bf3b74d78`;
stats_owned_feedback_live_result.json, stats_owned_feedback_live_console.log,
stats_owned_feedback_response_content.json.txt, stats_owned_feedback_candidate_*.txt,
stats_owned_feedback_combined.diff and stats_owned_feedback_independent_assessment.json.
Original report, source, frozen plan and acceptance were not rewritten.

Generation resource/model/request/source checks passed; no infrastructure or
security failure was recorded. One-use authorization and native transport expired,
source snapshots unchanged, staging empty. Default model stays Qwen3. No Docker
job/probe or generated-code/test execution ran; no new Docker inventory claim.
Post-run resource readiness passed and **30/30 focused offline mock integration,
line-array and inventory regressions passed**. Full suite not run. Evidence:
stats_owned_feedback_post_readiness.json and stats_owned_feedback_post_regression.json.

Stop same-task correction generation. This controlled instance did not respond
to the feedback; it does not establish that feedback never helps. Do not loosen
the return contract, hand-repair the candidate into an independent success, or
introduce an automatic correction loop. Reassess presentation/model suitability
offline before proposing another experiment. No new live request is prepared.

## Offline reassessment: request delivery checked, model switch unjustified

Reconstruction from the frozen template and actual fresh region IDs exactly
matches the native transport's recorded payload SHA-256. The precise missing-return
feedback is present; after normalizing IDs, only the task description changed from
the earlier request. Source context, system message, schema and options stayed
fixed. A deterministic HTTP mock using installed Ollama SDK0.6.3 preserves the exact
messages/schema/settings, with its existing tools=[] default. This supports the
client-side delivery path; historical raw HTTP request bytes were not retained and
server attention/internal decoding cannot be reconstructed from these records.

The newline pattern accepts an ordinary return statement. The response reported
3449 prompt and 304 output tokens against context8192/output-cap4096, and normal
completion; no available evidence identifies truncation or a token-budget stop.
The previous incorrect implementation appears as reference at the end of the task
description, alongside demands to preserve the output and restage both original
stubs. Reference anchoring, competing preservation/correction demands and a small
model's reasoning limitations are plausible hypotheses, not confirmed causes.
No new live experiment was sent to test them.

Historical local evidence reviewed without rerunning it:

| Model | Step38B static tasks | Step41 normalize vectors |
| --- | --- | --- |
| Qwen3 4B | 2/2 | 12/12 |
| Coder3B | 1/2 | 7/12 |
| Coder7B | 1/2 | 7/12 |

Coder3B additionally has the verified eight-vector summary helper result; its
whole-main stats attempt failed. These are different tasks/interfaces and tiny
samples, not a common aggregate score or current model leaderboard. They do not
justify switching ALFHA's default, downloading models or repeating this correction.

The missing-return observation is now also available as existing report-bound
owner notes in evaluations/runs/stats_owned_feedback_owner_findings.json, with a
readable summary in stats_owned_feedback_review_summary.txt. Rebinding those notes
to the older report is rejected. Notes are explicit review data, not authenticated
authority, automatic task acceptance or a new generation grant. This reuses the
existing viewer; it adds no production execution/approval capability.

**31/31 focused SDK-serialization/review/inventory tests passed** after readiness
passed. No live model, argparse instance or candidate function ran; sources and saved evidence
remain unchanged and staging empty. Full suite not run. Trace and model-table
source references are retained in stats_owned_feedback_offline_analysis.json.

Next practice for a different useful task: concise per-API postconditions, including
the exact required return and preservation boundaries, without placing a wrong
solution at the end as a copy template. This is offline authoring guidance only,
not a changed production prompt, a newly frozen trial or demonstrated improvement.
