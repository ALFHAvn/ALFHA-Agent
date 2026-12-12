# Task Manager search: valid edit, static contract failure

A separately approved correction later repeated the same global flag. See
SEARCH_ASSISTED_REVIEW.md for preserved evidence and a separately labeled one-line
Codex draft. No model success, execution or application is implied by that draft.

The freshly approved CLI invocation at e6fc9b1 sent exactly one request. Fresh
source/task/command checks, exact structured confirmation and mandatory generation
resource/model/completion checks passed. No retry, execution or application followed.

## Actual generation result

| Observation | Result |
| --- | --- |
| Requests / responses | 1 / 1 |
| Response time | 14.984 seconds |
| Loading / prompt / generation | 9.048 / 0.637 / 5.102 seconds |
| Prompt / generated tokens | 2,159 / 525 |
| Completion | done=true, done_reason=stop, no thinking content |
| Proposal | Valid v3 region edit, 1/6 operations, no rejected actions |
| Changed files | main.py only, inside the selected function |
| Syntax | AST and independent compilation without execution passed |
| Static task completion | **Failed: --search was not list-only** |
| Functional cases executed | 0; functional correctness untested |

The model registered --search twice: root parser at candidate line11 and list
subparser at line15. The requirement explicitly permits it only on list. Both
registrations are inside the authorized file/function range, so this is a task
contract failure, not a filesystem authorization failure. Structural readiness
is not task acceptance. Do not weaken that criterion merely because ordinary
after-list search commands might work.

Static inspection found lowercasing on both query and title, substring search,
literal query spaces, empty-query all-match behavior and sequential pending/search
filters. The listing print format, add/complete and error branches were preserved;
storage and all outside-region bytes matched. These are static findings, not
executed CLI outcomes. The root flag could also interact with subparser defaults;
no such behavior was executed or scored.

Confirmed cause: the model added extra argument scope despite the explicit task.
Reasoning behind that decision is unknown; no thinking trace was returned. No
fake tools, wrong edit arguments, matching failure, exhausted budget, transport
failure or token truncation caused this result. Native tools/recovered calls were
zero by design. No claim of improved repeatable model reliability is made.

## Evidence and closure

Exact full main.py SHA256:
`c895e79f8eefef064ecb5b2ea2c184342b7faf5eab5dee429a092f8e505b71e3`.
Unchanged storage.py:
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
Raw report: evaluations/runs/task_manager_search_live_result.json,
SHA256 `520a9c2d52ca2aaeb9f223982041887e4d399815edeb9afb7504285162f91fee`.
It preserves the original request manifest, raw response, candidate snapshots,
diff, preflights, timings, generation evidence and cleanup. Separate files:
task_manager_search_main.py.txt, task_manager_search_storage.py.txt,
task_manager_search_diff.txt and task_manager_search_assessment.json.

The previous zero-request confirmation rejection remains separately preserved;
it is not counted as another generated candidate. This fresh confirmation was
derived from verified saved preview data, with failure-dependent branching. No
wrapped-hash transcription was used to authorize the request.

Authorization expired; all five earlier protected projects and the clean search
baseline matched, temporary staging was empty and original dirty main.py state
remained unchanged. No Docker job/probe or generated-test execution occurred.
No fresh Docker isolation/inventory result is claimed in this generation-only stage.

## Small offline improvement and next correction review

Existing review_python AST advisories now flag the same literal option on a known
root parser and its known subparser, showing locations and intended-scope warning.
This is advisory, not automatic rejection or behavior proof: duplication may be
intentional in another project, and dynamic helpers/rebinding are not resolved.
Old raw evidence is unchanged; the independent assessment records the new warning.
No tool, security policy, budget, default model or automatic generation path changed.

**58/58 focused trusted regressions passed** (review notes, mocked command,
frozen task and correction-plan compatibility). Logs/readiness/status are retained
as search_result_review_* under evaluations/runs/. Not a full-suite result.

Fresh correction plan: evaluations/task_manager_search_correction_plan.json,
SHA256 `8bf46a2ac4160cc1f49bf2977ce623b1804d9110d52e7fe7f0bc700d18222edc`.
Task: pilots/task_manager/search_correction_task.json. Only observed registration
feedback is appended to the original description. It explicitly forbids a root
--search, retains global --file and asks for the full corrected main. No solution
code or hidden expected values are supplied. The baseline remains unsolved;
the failed candidate was not installed. This is a feedback-assisted reconstruction,
not an automatically applied one-line repair or an unaided first attempt.

Proposal for separate approval: one Coder 3B generation-only invocation via
coding_review, matching the full frozen template with fresh IDs. Same exact source,
main.py original lines8–36, read-only storage, acceptance, bounded-direct settings,
six operations and HTTP180 timeout. Fresh 4 GiB RAM/10 GiB commit, model/source/
request/completion checks; stop on mandatory failure. No retry, candidate tests,
execution, source application or permission expansion. Preserve the new result
and expire its grant. A functional binding is premature until scope is corrected.
