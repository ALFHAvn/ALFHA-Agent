# Reviewer-localized search statement correction

The subsequently approved invocation at 11ef412 returned a 35-line replacement for
the one-line selection and failed the task. It was not executed. Authorization
expired; no retry or source application. See the result below. The command/plan
below are consumed historical evidence, not permission for another invocation.

Preparation record before approval: no live model request, candidate execution or
source application occurred. This was a proposed localized repair after explicit diagnosis,
not independent feature implementation or independent discovery of the defect.

## Why this scope

Coder copied the full function unchanged. Qwen3 retained the defect and copied the
module guard into main. Regenerating the entire function was unnecessary for this
diagnosed correction. The existing region protocol already supports a nonempty
exact range with empty replacement; no new operation or automatic repair is needed.

The coding_review pinned-plan adapter now accepts its existing legacy presentation
when that exact plan requests it. Default whole-function usage is unchanged.
An unsupported mode or mismatched frozen template fails before dispatch. The
underlying source/link checks, atomic resolution, six-operation ceiling, one-use
confirmation, readiness and security boundaries are unchanged.

## Exact proposed scope

- Plan: evaluations/task_manager_search_statement_plan.json.
- SHA256: 50993104931cc2171ce8f3af67e2623c738604d2613a9714a7fcb3428bb9cbc6.
- Task: pilots/task_manager/search_statement_task.json.
- Source: workspace/task-manager-search-feedback-context, unchanged failed Coder
  context; not the later Qwen3 candidate and not a manually repaired draft.
- main.py SHA256: 1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4.
- storage.py SHA256: 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02.
- Only main.py line **11** is mutable: the root parser --search registration.
  Target SHA256: e512ca4bb23c5744037a76a1953d24a163e454c1fdea97d3617198f496fbda31.
- main.py/storage.py remain readable; storage.py is read-only. All other source
  bytes, files, function declarations and module entry points are outside the range.
- Exactly one qwen3:4b generation-only request, no retry. Same expected digest
  359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
- Strict version3 region JSON, six-operation ceiling, bounded-direct options,
  context8192/output4096, temperature0, think=false and HTTP180 timeout unchanged.
- Fresh generation readiness 4 GiB RAM/10 GiB commit and exact model/source/request/
  completion verification are mandatory; stop on failure. No default-model change.

The selected line was localized by a reviewer using the recorded diagnosis and
verified source, not inferred by the model. The response must address that range
only. No corrected candidate or replacement code is supplied in the task. The
original complete search behavior, output, pending/add/complete/error preservation
and no-listing-writes requirements and fixed acceptance manifest remain unchanged.
Different selection/presentation/editing instructions mean this is not a controlled
single-variable comparison with the earlier whole-function attempts.

## Actual offline evidence

38/38 focused mocked workflow/plan tests passed, including exact statement removal,
unchanged surrounding bytes/read-only source/original Git state, expiration and
rejection of presentation/template mismatches. The successful replacement is a
trusted test fixture, not a model success or delivered Task Manager candidate.
15/15 separate data/inventory checks passed after freezing the new plan. These are
overlapping focused suites, not a combined full-suite result.

A real CLI preview with transport and confirmation blocked exited0; source states
were unchanged and staging was empty. Evidence under evaluations/runs:
statement_region_tests.log/.json, statement_region_readiness.json,
search_statement_data_tests.log/.json, search_statement_data_readiness.json,
search_statement_preparation.json and search_statement_preview.log.
Normalized request size is 9,260 bytes; no token/speed/correctness improvement is
inferred from fewer bytes. No historical task/manifest/output was overwritten.

## Historical command, approved and completed once

Run from [local path redacted]

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_statement_task.json --model qwen3:4b --plan evaluations/task_manager_search_statement_plan.json --plan-sha256 50993104931cc2171ce8f3af67e2623c738604d2613a9714a7fcb3428bb9cbc6 --generate --model-digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7
```

The exact fresh confirmation is still required. No older approval is revived.
After any approved attempt inspect applicability, changed bytes and every original
static requirement. Preserve response/diff/candidate hashes, timing, errors,
expiration and source/staging integrity. Do not equate JSON/AST acceptance or a
localized model edit with functional correctness or independent implementation.
No candidate execution/tests, Docker jobs or source application are in this scope.
Any later execution needs separate exact-candidate review and approval.

## Actual result — 2026-10-28

| Observation | Result |
| --- | --- |
| Requests / responses / retries | 1 / 1 / 0 |
| Model / response time | qwen3:4b / 11.204 s |
| Load / prompt / generation | 3.763 / 0.669 / 6.609 s |
| Prompt / output tokens | 1,825 / 501 |
| Completion | done=true, stop, no thinking text |
| Proposed / selected lines | 35 / 1 |
| JSON / region ID | valid / authorized |
| Accepted edits / budget | 1 / 1 of 6 |
| AST parsing | passed |
| Independent compilation, without execution | failed: 'return' outside function, line71 |
| Original static task | **failed**: global --search remains |
| Candidate execution / functional results | not run / not established |

The returned lines exactly copy baseline lines11-45, rather than addressing only
line11. This reproduces the function tail and module guard. The controller's saved
result equals original prefix + supplied replacement + original suffix exactly;
read-only storage is unchanged. This is not evidence of a wrong-offset write or
filesystem authorization escape. A selected byte range can receive multiline text,
and copying that text changes the AST scope of otherwise untouched suffix bytes.
Git's diff alignment shows the duplicate block near the end, which must not be
mistaken for the actual selected target. The model ignored the statement-only
instruction; no corrective effect was made.

The recorded AST-only validation passed and marked structural review readiness.
That does not establish compilability: independent non-executing compilation
rejected the preserved candidate. Neither AST acceptance nor a narrower target
ensured completion. The compilation failure is a model-code defect plus a known
AST-only validation limitation, not a failed runtime-isolation check. Do not execute
this visibly out-of-contract candidate or count it as an assisted repair success.

Preserved candidate main.py SHA256:
e2b2577c8c30d6f8a89a9b8a9deb8467e5dfc85c4bd1d83aa2944dcc342b95c6.
storage.py remains 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02.
Exact report evaluations/runs/search_statement_live_result.json SHA256:
342041576c6ade8baef1adf8e95fd16cc0dc3f4666f7459a1ea47974fd0c868a.
The response, proposal, both exact snapshots, diff, assessment and scope analysis
are retained as search_statement_* artifacts in the same ignored directory.

All required inline/resource/model/source/request/completion/staging checks passed.
Approval and transport expired, default generation stayed disabled, all six original
source states and the failed-context repository were unchanged, and staging was
empty. No retry, candidate execution, Docker operation or source application ran.
No fresh Docker inventory/isolation outcome is claimed.

## Offline wording correction after the failed run

The actual version1 system prompt simultaneously said `new_lines=[] means empty
replacement` and `No execution, new files or deletion`. The latter did not explicitly
distinguish file deletion from removal of selected text. This ambiguity is confirmed;
that it caused the model's oversized copy is **not established**.

Version2 now says no file deletion and explicitly permits requested removal of
text within the selected region. Host rules/permissions, version3 response schema,
exact-match/atomic validation, six-operation ceiling and one-use authorization are
unchanged. File deletion remains unsupported. No response was repaired or rescored.
The original builder and system text were preserved before modification in
search_statement_request_builder_at_run.py.txt and prompt_wording_evidence.json
(both filenames have the search_statement_ prefix).

55/55 focused trusted/mock regressions passed, including allowed empty-region
replacement, rejected file deletion and existing CLI/plan/inventory compatibility.
Logs: search_statement_post_tests.log/.json and post_readiness.json under
evaluations/runs. No new full-suite result or improved model performance is claimed.
Old frozen templates retain version1 and cannot silently match newly built version2
requests; do not rewrite historical plans to make them pass. No new live plan is
prepared here. Review compile-only validation and exact selected-source presentation
offline before deciding on any further separately authorized generation.

## Subsequent offline compilation review

The existing saved-source review now records parsing and compilation outcomes
separately, after snapshot hashes and size/node bounds. The original native report
is unchanged. Reinspection of this exact candidate reports main.py AST passed,
compilation failed at line71 and overall revision required, despite the historical
AST-only ready_for_review flag. The summary command exits2. Storage compiles without
execution; no behavior or policy acceptance is inferred for either file.

100/100 focused review/checklist/acceptance/inventory tests and 2/2 targeted mocked
workflow integrations passed in separate runs. The integrations show that both
valid review flow and reporting of parse-valid/compile-invalid code work while
preserving original sources and existing structural flags. No new full-suite result,
live generation or candidate execution is claimed. Evidence is retained under
evaluations/runs/compilation_review_* including preserved_summary.txt and
preserved_evidence.json. No original report, candidate, fixture or manifest was
rewritten, and no execution permission was created.

## Offline selected-source presentation review

The saved successful pending-list function request explicitly included selected
source lines (main.py 8–33). The failed search statement request displayed only
the selected range (11–11), alongside full-file source context. The returned
35-line source tail is recorded in the scope analysis above. These differences
are confirmed, but the tasks and scope also differ; the evidence does not establish
that presentation caused success or failure. Hashes and comparison details are
preserved in evaluations/runs/selected_source_evidence.json.

An opt-in offline builder option now labels exact selected source separately from
full-file context, with an explicit warning against copying the enclosing function
or source tail into a smaller selection. The option does not alter existing CLI
requests or frozen plans. It supplies neither a solution nor an automatic repair.
No live comparison or improved coding-performance claim follows from this change.
