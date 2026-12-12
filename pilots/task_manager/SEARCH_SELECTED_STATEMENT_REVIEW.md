# Exact selected-line search correction: approval review

The separately approved single invocation at **217063f** has completed and failed
the task: Qwen3 returned the original statement unchanged. The controller rejected
the no-op; zero edits were staged. Approval/transport expired, no retry or candidate
execution/application occurred. The preparation and command below are historical
scope, not permission for another invocation. This was a reviewer-localized
correction, not independent defect discovery or a new feature.

## Frozen request and source

- Plan: `evaluations/task_manager_search_selected_statement_plan.json`.
- Plan SHA256: `f24d739eda792e81a533e2629ec27b591c47c14f3d00822353f5dc94b5095599`.
- Exact system/user messages and strict response schema are retained in the plan's
  `template.normalized_payload`; only ephemeral region IDs are regenerated and
  normalized by the established verifier.
- Unchanged task: `pilots/task_manager/search_statement_task.json`, SHA256
  `6ce2e45c9b634dfc3bbd8cd5e4bddd6e2d342ab1d4fe2421ac23c7bb4635536a`.
- Source: `workspace/task-manager-search-feedback-context`, clean owned failed
  context at `46ba6d85ee6e062d359e46621988791c92d79f7d`.
- `main.py`: `1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4`.
- `storage.py`: `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
- Only `main.py` line **11** can be replaced, in isolated disposable staging.
  `main.py` and `storage.py` are readable; storage is read-only. All other files
  and source ranges are outside edit permission.

The new card explicitly displays this exact selected line, including indentation:

```text
    parser.add_argument('--search', type=str, default='')
```

Its target SHA256 is
`e512ca4bb23c5744037a76a1953d24a163e454c1fdea97d3617198f496fbda31`.
The unchanged user request asks for list-only search, keeping global `--file`,
the existing list-specific search registration, all command/error branches and
every other behavior. No corrected replacement or reference solution is supplied.
The new system suffix distinguishes selected lines from full-file context and
warns against copying the enclosing function or source tail into a small selection.

## Proposed execution scope

Exactly **one** Qwen3 4B request, digest
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
Use bounded-direct: `think=false`, temperature0, context8192, output4096,
HTTP timeout180 seconds. Strict version3 region JSON, at most six operations;
there is only one authorized region and each ID may appear once. No retry,
corrective request, fallback, generated-code/test execution or source application.

Fresh 4 GiB available RAM / 10 GiB commit headroom, workload exclusion, model
identity, source/target/request integrity and completion verification are mandatory.
Stop on unavailable evidence or failure. No threshold, default-model, Docker or
security-policy change. Docker is not involved in this generation-only trial.

## Independent acceptance, outside the model response

The plan freezes all criteria under `independent_static_acceptance`:

1. Native strict schema/region validation succeeds; exactly one actual authorized
   edit, no no-op, duplicate/unknown region, unexpected fields or paths.
2. Hash-checked retained Python passes both parsing and compilation without
   execution. Missing evidence is failure. Historical AST-only readiness is not
   sufficient.
3. No root `parser.add_argument('--search', ...)` remains; the original single
   `list_parser` registration, global `--file` and list `--pending` remain.
4. Exact baseline bytes before and after the selected target are unchanged;
   storage and all original files remain unchanged.
5. Candidate module AST, ignoring source locations, equals baseline AST after
   removing only that root registration expression from `main`. This preserves
   the complete `main(argv=None)`, imports, all other statements, command/error
   branches and the module guard. Comments/blank replacement may pass; injected
   executable statements or a copied source tail cannot.
6. All checks pass, budget use is one within the unchanged six-operation ceiling,
   original source integrity and staging cleanup are verified.

The original search and pending functional manifests/hashes are retained unchanged.
These static criteria do **not** establish functional correctness; no candidate
execution or functional score is authorized. Proposal applicability and complete
static success must be reported separately, including failures.

## Single entry point after separate approval only

Run from `[local path redacted]` using the following single command. It verifies
the pinned command, plan, task, acceptance, fresh regions and protected source in
the same process before and after exact confirmation. Do not coordinate separate
verifier scripts, discover temporary directories or reuse old confirmation hashes.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_statement_task.json --model qwen3:4b --plan evaluations/task_manager_search_selected_statement_plan.json --plan-sha256 f24d739eda792e81a533e2629ec27b591c47c14f3d00822353f5dc94b5095599 --generate --model-digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7
```

Confirm only `generate-one CURRENT_PAYLOAD_DIGEST` printed by that invocation.
This document/plan/command is not an approval. Confirmation grants at most one
request, expires on completion/abort, and cannot be restored from saved JSON.
Preserve exact response, candidate snapshots/hashes, diff, parse/compile results,
scope/AST comparisons, resource/timing/completion evidence and rejection details.
Afterward verify expired authorization, unchanged sources and discarded staging.

## Actual preparation evidence and limitations

63/63 focused trusted/mocked workflow, transport, plan and inventory tests passed.
17/17 subsequent data/inventory tests passed, including the frozen plan and a
trusted AST/compilation oracle showing that a local correction passes whereas the
historical oversized-tail pattern fails despite preserving byte prefix/suffix.
These are overlapping focused suites, not a full-suite result or model success.
A real CLI preview exited0 with transport/dependency API/confirmation blocked:
zero requests, original sources unchanged, zero edit budget used, staging empty.
Evidence is retained under `evaluations/runs/selected_statement_*`.

The CLI adapter now carries the explicit boolean option through preview and live
request rebuilding; default and legacy behavior are unchanged. A toggled option
with a mismatched template or changed execution context fails closed. Historical
plans/command pins were not rewritten.

This differs from the historical failed request in both selected-source presentation
and the previously clarified version2 file-deletion wording. One trial cannot
establish causality or repeatable reliability. If successful, prefer reviewing a
useful end-to-end correction over another broad benchmark; any functional execution
or source delivery still requires separate approval.

## Actual approved outcome

Exactly one real Qwen3 request completed in **11.953 seconds**, with `done=true`,
`done_reason=stop`, 1,957 prompt tokens and 115 output tokens. Ollama reported
9.5145 seconds model loading, 0.7593 prompt processing and 1.5313 generation.
No visible thinking text was returned; thinking-token count and time to first
token were unavailable. There was no timeout or recorded completion failure.

The document used valid version3 JSON and the actual authorized region ID. Its
one `new_lines` element exactly equalled the old line shown above. Host validation
rejected it with `old_text must be nonempty and replacement must change it`.
Budget consumed **1/6**, accepted edits **0**, no unauthorized operations, no
malformed JSON, no recovered proposals or native tool calls (this interface uses
one structured response). The diff is empty. The root registration defect remains.

There is no staged candidate or generated candidate hash. Parsing/compilation,
candidate AST equivalence and functional execution were **not performed**: the
rejected proposal must not be relabelled as an accepted candidate or a compiled
solution. All original/context files, including the complete function and its
surroundings, were independently verified unchanged after the run.

Compared with the historical statement request, the response stayed within one
line rather than copying 35 source lines. However, it made no correction. Both
attempts failed task completion; neither repeatable reliability nor prompt
causality follows from this observation. This was a model no-op, not a transport,
operator-context or runtime-isolation failure. No isolation failure was recorded;
no Docker operation or fresh Docker-inventory claim is involved in this trial.

All inline source/model/request/completion checks passed. Generation readiness
samples before dispatch showed at least 5.11 GiB available RAM / 20.01 GiB commit
headroom, above the unchanged 4/10 requirements. Authority and transport expired,
default generation stayed disabled, the client closed, all six protected original
source states and the failed context matched their frozen snapshots, and host
staging was empty. No candidate code/tests ran or source changes were applied.

23/23 appropriate post-run trusted/mocked regression checks passed after readiness
passed. This is a focused result, not a new full-suite result. Tests cover no-op
feedback, presentation binding/tampering, context mismatch, compilation diagnostics,
frozen-plan data and regression inventory. No production/controller code changed
during or after this attempt.

Complete evidence is retained under `evaluations/runs/selected_statement_*`:
live_console.log, consumed.json, live_result.json (exact native report bytes),
request.json, response.json, response_content.txt, proposal.json, diff.txt,
assessment.json, post_readiness.json and post_tests.log/.json. Exact report SHA256:
`015525d49fc80b0b61479cc93db7849ec63923aae87bca3e7c247e1afffa14a7`.
The inspected baseline remains in the native report; no missing candidate snapshot
was reconstructed. Earlier reports, plans and candidate evidence are unchanged.

Next safe step: review the existing no-op diagnostic for a concise, actionable
explanation of what was rejected and what remains unchanged. Do not repeat this
generation, add a broad comparison or count a hand-authored fix as a model success.
Any corrective live request would need separate review and approval.
