# Task Manager review-only pilot

## Trusted baseline

The user-selected disposable project is
`[local path redacted]`.
Tracked first-party baseline copies are retained in `pilots/task_manager/` so the
ordinary source and tests remain reviewable independently of ignored workspace
storage. Do not reset or overwrite the disposable project if it later changes.

The CLI implements add/list, exact titles, unique IDs and JSON persistence.
Writes serialize to a temporary sibling file before replacement. This is a small
pilot, not concurrent multi-process storage or an untrusted-path security boundary.
`complete ID` routes to an explicitly unfinished `complete_task` API. Until the
feature is implemented, it reports that limitation and exits 2.

Six trusted offline baseline tests passed: missing storage, unique IDs and titles,
round-trip preservation/order, blank-title rejection, invalid storage preservation,
and CLI add/list. Only first-party baseline code ran. The tests do not establish
that completion works, and no model output exists for this pilot yet.

## Fixed task and review criteria

ALFHA may read all four files. Only `storage.py` and `test_storage.py` may change;
`main.py` and `README.md` are read-only. Both editable files must change.

Implement `complete_task(path, task_id)` without changing its signature:

- Match the exact case-sensitive task ID; set only that task's `completed` flag.
- Preserve its title/unknown fields, unrelated tasks and list order.
- Persist the state through existing JSON helpers; return True when found.
- Repeated completion returns True without further state changes.
- Missing IDs return False without changing or creating storage.
- Invalid JSON/storage errors propagate and existing bytes remain untouched.
- Preserve existing APIs and all six baseline tests. Append deterministic
  temporary-file unittest cases for success/reload, repetition, missing IDs in
  existing/absent storage, unrelated-task/field/order preservation, and invalid JSON.

Independent review will inspect the exact diff, both resulting ASTs, preserved
baseline test ASTs and coverage of those cases. Static/manual inspection is not
functional verification; no generated implementation or tests may execute without
separate approval. CLI read-only file hashes and all source fixtures must match.

## Prepared live scope — not yet authorized

Plan: `evaluations/runs/task_manager_pilot_preparation.json` (ignored local data).
SHA-256: `94955d36eb46bfb25c941845b7d60a5dde289bd7ce0ff966f72cd135514e1f8a`.
Starting disposable Git commit: `a1453bb25c4029892d9eae7a5b6832f79afc8838`.

Proposed scope is exactly one `qwen3:4b` bounded-direct request (`think=false`,
4,096 output tokens), 180-second transport timeout, strict v2 line-array protocol,
six-operation maximum, and no retries. The frozen payload is 23,192 serialized
bytes; no token estimate or context-fit guarantee is implied. Existing resource,
dependency, completion, exact-match, link/path and atomic staging guards apply.
Fail closed on unavailable evidence; no timeout increase or silent input truncation.

Preparation verified all four fixture byte copies and the source snapshot,
performed isolated inspection and discarded staging. It sent zero requests.
Approval must be separate and bind to this plan. It would permit generation and
isolated staging only: no generated-code execution, automatic correction, source
application, new files, default-model change or permission expansion.

Evidence: `evaluations/runs/task_manager_baseline_tests.log`,
`task_manager_baseline_readiness.json` and the fixed preparation JSON. Existing
ALFHA regression results remain separate; no new full-suite result is claimed.

## Approved attempt outcome

The owner approved continuation of the fixed single-request scope. Exactly one
request completed in 20.734 seconds: 4,747 prompt tokens, 1,026 generated tokens,
3.647 seconds loading, 1.672 seconds prompt processing and 15.247 seconds generation.
Completion was done=true/reason=stop with no returned thinking. No retry occurred.

Both proposed operations were charged (2/6), but the atomic batch was rejected:
the storage target included an extra empty line before the unfinished raise.
The exact-match controller reported zero matches and applied neither edit.
Result: zero of two required files changed; task failed. The unchanged baseline
still parses; that does not mean the requested feature was implemented.

Inspection of the unapplied proposal also found a nested completion definition,
no persistence call, tests using an unimported complete_task name, comparisons
against original incomplete task dictionaries, an unknown-field fixture that was
not persisted, and no new invalid-JSON test. Its absent-storage case used a relative
path outside the temporary fixture. These are observations about proposal text,
not results of executing or reconstructing a repaired candidate.

Authorization expired; the source snapshot and all four fixture hashes matched;
the pilot repository stayed clean; no temporary Git staging remained. All 18
focused report/acceptance regressions passed afterward. No generated code/tests
ran, no source application occurred, and no default/security settings changed.

Complete ignored evidence: `task_manager_pilot_result.json`,
`task_manager_pilot_assessment.json`, `task_manager_pilot_consumed.json`,
`task_manager_pilot_test_readiness.json` and `task_manager_pilot_regressions.log`
under `evaluations/runs/`. The raw proposal, rejection diagnostic and unchanged
final snapshots remain preserved. No successful diff or functional score exists.

Next safe work should address review of localized function replacements and test
integration with mocked cases, without normalizing targets or automatically
repairing this response. A new live attempt requires separate authorization.

## Prepared localized-guidance follow-up — awaiting separate approval

Fixed plan: `evaluations/runs/task_manager_followup_preparation.json`.
SHA-256: `d2d6dff9a990afc1fec18196d9af5bd28d9d7dfd14a983c672361a1b02f3436d`.
Prompt version: `v2-localized-integration-1`.

Exactly one proposed fresh generation request, not an automatic retry of the old
authorization. Original task/user message, all four source fixtures, source snapshot,
acceptance criteria, JSON schema, model and settings are unchanged. Preparation
asserted byte/data equality for those fields. Only the system instructions gain
the localized function/test integration guidance from commit c415623. The payload
is 23,965 serialized bytes. No context-fit or improved-quality claim is implied.

Scope stays Qwen3 4B bounded-direct, 4,096 output tokens, 180-second transport
timeout, six operations, one response and zero retries. Only storage.py and
test_storage.py may be staged; main.py and README.md remain read-only. No code or
test execution, source application, permission expansion or default change.

Fresh resource checks passed for preparation, source/fixture hashes matched,
authorized inspection staging was discarded and zero requests were sent. Live
readiness must be checked again after approval. The question is whether this
system-only guidance produces an applicable, integrated implementation and tests;
one attempt cannot establish repeatable reliability or causality. Preserve the
old failed response and report independently. Review exact edits and requested
semantics even if syntax and generated-test structure pass.

No implementation changed during this preparation, so no additional regression
suite was run. The instruction milestone's 30/30 focused result remains separate.

## Localized-guidance attempt outcome

The owner explicitly approved this follow-up. Exactly one request ran, completing
in 25.844 seconds: 4,877 prompt tokens, 974 generated tokens, loading 9.280 seconds,
prompt processing 1.790 seconds and generation 14.599 seconds. No thinking content
returned; completion was done=true/reason=stop, below the 4,096-token cap. There is
no evidence of transport timeout or token-limit truncation.

Again two operations were charged and zero files changed. The storage proposal
was exactly identical to the previous attempt, including the extra blank line in
old_lines, nested function and missing persistence. Atomic prevalidation rejected
the whole batch. The overall response differed: its unknown-field test fixture
was now persisted, but imports and changed-state assertions remained incorrect,
and the final proposed invalid-JSON test ended in an unfinished write_text line.
These are inspection findings for unapplied text, not executed test results.

Static task completion remains false. Both sources/fixtures and disposable Git
status stayed unchanged, staging inventory was empty, authorization expired and
27/27 focused advisory/report regressions passed. No repair, retry, generated-code
execution or source application occurred. Evidence is retained separately as
`evaluations/runs/task_manager_followup_{result,assessment,consumed,test_readiness}.json`
and `task_manager_followup_regressions.log`. The original failure is preserved.

This single follow-up did not improve completion; it cannot establish general
model reliability or a causal prompt-effect estimate. Further prompt-only reruns
are not justified by these observations. Next consider an offline design for
controller-selected, content-bound edit regions to avoid asking the model to
reproduce old source, while retaining exact identity checks, atomic validation,
file scope and operation limits. Do not enable a new protocol or live experiment
without its own review.

## Offline selected-region preview

A fresh first-party mock document demonstrated the offline resolver against the
unchanged pilot source. It did not reuse or repair either failed model response.
Selected ranges were storage.py's unique unfinished raise statement (line 61)
and all of test_storage.py (to permit both its import and new tests). The manifest
retained exact source bytes/hashes; the document supplied region IDs and new_lines.

Two operations resolved to data, then a trusted demonstration adapter staged it
only through MultiFileTask. Both editable files changed; main.py and README.md
remained byte-identical. The implementation text uses an exact ID comparison,
conditional flag update, save_tasks and boolean returns. All six baseline test
method ASTs were preserved. Six new test methods cover persistence/other fields,
repetition, missing IDs/storage, case-sensitive matching and invalid JSON.
Those six methods were **not run**. AST validation passed and advisory notes were
empty; implementation behavior remains unverified.

The source snapshot and all four tracked/source fixture hashes matched afterward,
the pilot Git repository stayed clean and no temporary Git staging remained.
No model calls, candidate execution, live authorization or source application
occurred. The original failed proposals remain separately preserved.

Evidence (ignored local files under evaluations/runs):
`task_manager_region_preview.json`, `task_manager_region_preview.txt`, the trusted
demonstration driver `task_manager_region_preview.py` and its readiness report.
The JSON contains the full manifest, mock proposal, diff, final snapshots/hashes,
static review and cleanup evidence. It is an offline demonstration, not a model
success or a runnable authorization plan. No new regression result is claimed;
the preceding resolver milestone's 37/37 focused tests remain separate.

### Adapter boundary review

Observed in this demonstration: explicit original file scope, guarded source
inspection, source/fixture freshness checks, one-use region resolution, temporary
workspace validation before writing, static validation and final owned cleanup.
The pure resolver itself still performs no filesystem or authentication checks.

Before any production/live adapter, provide an explicit region-selection preview
and confirmation, a strict response schema exposing only current IDs, one-request
authorization and completion gates, complete interruption/failure reporting,
and deterministic adapter tests for missing/stale evidence and partial-write
cleanup. Preserve the existing model/resource/security limits. A temporary script
and happy-path preview do not establish those guarantees for a live workflow.
Region IDs in this saved report are consumed evidence, never permits.

Recommended next development is a reusable **offline-only** guarded adapter and
its failure tests. Keep it disconnected from model generation and source writes;
review that concrete implementation before proposing a separately authorized trial.

## Prepared one-use native region request — awaiting approval

The separate live API is implemented and mock-tested; see [REGION_GENERATION.md](../architecture/REGION_GENERATION.md).
No native generation has run. Fixed plan:
`evaluations/runs/task_manager_region_live_preparation.json`.
Plan SHA-256: `de2d7e71610d48fd25236af81521d002fa0e5b7814cb8725a6701220d9371d22`.
Template SHA-256: `f1fe67d097781c97379d74a76a7607715f87fe8bdebd5b1a52f26a08b505266f`.

Proposed scope is exactly one fresh Qwen3 4B bounded-direct text request, permitting
fresh session IDs only within the identical template. All original task/source,
file permissions and acceptance criteria remain unchanged. Select the unique
storage stub at line 61 and test_storage.py lines 1–68; read main.py and README.md
without edits. Six operations, 4,096 output tokens, 180-second transport timeout,
zero retries, no generated code/tests and no source application.

The actual wire digest must be recorded at runtime after template equality is
verified; old consumed IDs are not restored. The preparation handle was cancelled
and the plan grants no authority. Read-only API/model metadata matched the expected
digest, current generation readiness passed and all source/fixture hashes matched.
Checks must pass again on the newly approved attempt. Request explicit approval
for this template before calling the live prompt; no benchmark campaign is proposed.

## Approved live region attempt — task failed, matching succeeded

The owner approved exactly one request at implementation commit 032d16c. The
runner verified the frozen plan/template, fresh IDs and source fixtures, claimed
an exclusive consumed marker, then confirmed the actual runtime wire digest.
One native Qwen3 request completed in 25.657 seconds (37.359-second workflow):
2,924 prompt tokens, 1,170 generated tokens, loading 7.701 seconds, prompt processing
1.074 seconds and generation 16.556 seconds. Done=true/reason=stop, no returned
thinking, no token-limit exhaustion, no retries. Actual payload digest:
`4b9738b73345df51a2ae2e8d7f47854e204bac7a2605e003c32dea37beb00f38`.

The response was strict valid v3 JSON with both known region IDs. Two authorized
edits resolved and staged (2/6 operations); zero unknown IDs, unauthorized file
actions, native tool calls, recovered proposals or target-matching failures.
The combined diff and all four final snapshots/hashes are retained exactly.

Overall task completion is **false**:

- storage.py parses and preserves public signatures, but the outer complete_task
  only defines another same-named function. Static inspection shows no outer call
  or return; it would implicitly return None. No save_tasks call is present.
- test_storage.py was replaced with indented method fragments, deleting imports,
  the test class/setup and all six baseline test methods. It fails AST parsing
  with unexpected indent at line 1 and ends in an unfinished write_text call.
- Some intended success/repetition/order/unknown-field assertions appear in those
  fragments, but they are not a valid test module. Missing-ID/storage cases omit
  necessary after-call preservation checks; invalid-JSON coverage is incomplete.
- The diff is complete and reviewable as failure evidence, not a complete task or
  a ready/applicable source change. No candidate code or generated tests ran.

| Attempt | Files staged | Matching | Overall task |
| --- | --- | --- | --- |
| Original v2 | 0/2 | Rejected extra blank line | Failed |
| Guided v2 | 0/2 | Same rejection | Failed |
| Region v3 | 2/2 | Both exact regions applied | Failed static/implementation requirements |

This attempt avoided the historical matching failure but did not improve overall
completion. One attempt establishes neither repeatable reliability nor a causal
effect. A preparation limitation was identified before dispatch: the frozen task
still says return version 2, whereas system/schema require version 3. It was
preserved unchanged under the approval; the model returned v3. Its influence on
code quality is unknown. No transport truncation/timeout was observed. Retained
model parameters specify standard ChatML stop markers; request had no custom stop.

Authorization expired, no live grant/default-enable state remains, client close
completed, source snapshot/all fixture hashes matched and native Temp Git staging
inventory was zero. No source application or mandatory safety failure was observed.
Thirty-nine focused ALFHA regressions passed afterward in 80.230 seconds with
mocked model responses. Full suite, generated tests, functional checks and Docker
execution/probes were not run; Docker was not used by this text-only attempt.

Complete ignored evidence under evaluations/runs:
`task_manager_region_live_result.json`, `task_manager_region_live_assessment.json`,
`task_manager_region_live_closure.json`, `task_manager_region_live_diff.txt`,
`task_manager_region_live_review.txt`, `task_manager_region_live_preview.txt`,
exclusive `task_manager_region_live_consumed.json`, regression log/readiness and
the trusted one-use runner. Exact decoded model content/SDK metadata are retained;
raw HTTP wire bytes were counted, not archived as a packet/body capture.

Next safe work: separate business requirements from protocol wording in future
preparations without rewriting this evidence; assess whole-function versus body
replacement and preserving test scaffolding through narrower explicit selections.
Keep this an offline design exercise first. No automatic dedenting, wrapping,
source repair, extra live requests or source application is authorized.
