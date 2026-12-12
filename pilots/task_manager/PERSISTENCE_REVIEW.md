# Offline persistence feedback

The storage-only hand-authored implementation was successfully delivered on
2026-10-25 after explicit approval. Candidate hash:
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
Exact ACLs/attributes and other file hashes were preserved; rollback was not
required. The pilot retains one intentional uncommitted storage.py change.
Full evidence is in
`evaluations/runs/task_manager_application/delivery-corrected-approved-20261025/`.
The drafted tests and CLI remain unexecuted. This is not independent Qwen3 success.
`APPLICATION_STATUS.md` preserves the preceding failed application as history.

## Small improvement for the confirmed model failure

`task_manager_preparation.inspect_implementation(report)` now offers an explicit,
opt-in advisory review of hash-checked retained storage.py text. It checks for one
module-level complete_task with the expected signature and observes direct calls
to load_tasks(path) and save_tasks(path, tasks) in that function, excluding nested
functions, classes and lambdas. It does not read source paths from reports.

Missing persistence feedback is concrete:

> No direct save_tasks(path, tasks) call observed in complete_task. The requested
> feature must persist the updated tasks before returning True; an in-memory
> completed flag is insufficient. Keep missing-ID paths free of writes.

This is an advisory convention for this project's reviewed helpers. Equivalent
implementations can be flagged; inspect their independent evidence. Calls in
unreachable or unrelated branches can be observed, so even all expected calls
result only in `human_review_required`, never verified correctness. Name binding,
arguments' runtime values, successful-return paths, helper behavior and durable
storage still need review and separately authorized functional validation.

CLI (explicit saved interactive report, not its outer benchmark wrapper):

```powershell
.venv\Scripts\python.exe -B -m task_manager_preparation evaluations/runs/task_manager_delivery_saved_report.json --implementation
```

No generation, staging, edits or execution occurs. Exit 0 means observations are
available for human review; exit 2 means revision or missing evidence. The previous
`--baseline` test-preservation mode is unchanged; it cannot be combined with
`--implementation`. Embedded correctness claims or grants are ignored.

## Actual checks

58/58 focused ALFHA regressions passed under serialized resource-readiness checks,
including seven new tests for missing persistence, advisory-only positive evidence,
dead/nested calls, wrong arguments, signature/scope/hash/parse/size failures,
no file access/execution/mutation, and CLI errors. Existing review rendering,
checklist and disposable real-Git example tests also passed. These are ALFHA tests,
not execution of the Task Manager candidate/test module. No full suite was rerun.

Offline inspection of the preserved actual model snapshot
`0a4c6aa2a0c2eadd7a795520bc76eb4ec31b46f93fc774c8e3b39e4d9e4c92eb`
reports `needs_revision`, with no direct save call. The tested hand-authored
snapshot reports `human_review_required`, save observed at line 60. Neither was
executed in this inspection. Historical outputs/results remain unchanged.
Logs: `evaluations/runs/persistence_feedback_regressions.log`, readiness JSON and
`persistence_feedback_observations.json`.

## Next practical focus

Use this specific omission as review feedback when preparing the next genuinely
needed coding request; do not silently repair the model's candidate or credit
hand-authored delivery to it. Keep load, match/mutate, persist-before-success and
missing-ID-no-write requirements explicit in review. No new benchmark or framework
is needed. Any fresh generation, candidate execution, test delivery or source
application still requires separate approval. The interactive controller, default
model, six-operation budget, prompts, fixtures and Docker policy are unchanged.

## Requirement failures in the review summary

The generic saved-report checklist can now expose this existing advisory check
through **explicit caller selection**:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/task_manager_persistence_followup_fresh_saved_review.json --checklist --task-manager-requirements
```

`requirements_review.status` is `needs_revision` for the actual retained model
candidate. Its hash-bound diagnostic appears under `selected_check_result`, next
to the independent structural/AST evidence. Exit status is 2 for revision or
unavailable selected evidence. Successful call observations yield only
`human_review_required` (exit 0 for inspection, not task success). No automatic
test execution, code repair, source access or additional generation occurs.

The flag is valid only with `--checklist`. Equivalent API:
`checklist(report, task_manager_requirements=True)`. Default review behavior is
unchanged; embedded report fields cannot select the check, spoof its recomputed
result or create authority. Wrong selection types fail; invalid hashes/scopes
remain unavailable. Functional correctness and acceptance remain unverified.

80/80 focused ALFHA review/checklist/request regressions passed under resource
readiness, including five new integration tests covering failure propagation,
advisory-only positive observations, spoofed embedded claims, no source reads,
input immutability, unavailable evidence and CLI selection/exit behavior. No full
suite repeated for this narrow review integration. The separately drafted Task
Manager tests and CLI have not executed. Logs are in
`evaluations/runs/requirement_summary_regressions.log`; the actual historical
candidate's new summary is `task_manager_persistence_followup_requirement_summary.json`.
Original generation evidence is unchanged. No model reliability improvement is
claimed; this improvement makes a known failure visible before delivery review.

## Bounded repair planning from saved evidence

The same explicitly selected checklist now includes
`requirements_review.revision_plan`. It reuses the existing inspector and handles
only the confirmed missing-save pattern: one expected module-level complete_task,
an observed load, a literal successful return and no observed direct save call.
Other patterns require manual review; a save call in dead code never produces a
correctness claim or an automatically guessed repair.

For the latest retained model candidate, the plan binds storage SHA256
`419bdefa7fe19c5ecbc42882302b13effdf42b254b5c16268174f59a8fb9d059`,
locates the function at candidate lines 55–64 and successful return at line 62,
and proposes reviewing persistence before that return. It also requires keeping
missing-ID paths free of writes, propagating errors and preserving unrelated
fields/tasks/order. These are **candidate locations, not current source ranges**.
The plan contains no executable edits, region IDs, replacement text or grants.
Any subsequent edit must use freshly inspected, owner-authorized source regions.

`plan_implementation_revision(report)` is the data-only API. The status
`proposed_for_human_review` means only that the known omission has a bounded
review plan. Every verification obligation remains `unverified`; generation,
execution and source application flags stay false. No model-based or general
software planning capability is claimed for this task-specific helper.

84/84 focused regressions passed under resource checks, including four added plan
tests and checklist integration assertions: exact candidate identity/location,
missing evidence, unsupported patterns, nested-return exclusion, no execution or
source reads, immutable inputs and no implied permission. Full suite not rerun for
this narrow offline change. The actual retained-candidate output is saved in
`evaluations/runs/task_manager_persistence_followup_revision_plan.json`; regression
and readiness files use the `revision_plan_` prefix. Historical generation and
delivery evidence remain unchanged. No new live attempts or candidate tests ran.

Next useful action is a narrowly scoped review/repair of that failed candidate
rather than another whole-function regeneration or broad benchmark. Preparing a
plan is not permission to send it to a model, execute the repaired code or apply
it. The delivered working implementation must stay separate from model results.

## Advisory return-scope regression warning

Python notes now compare unique literal `return True` statements in same-named
module-level functions with saved baseline text. `true_return_scope_widened`
reports when the enclosing control-flow block path becomes a strict prefix of
its previous path. The latest model failure is detected: baseline line 62 was
inside For.body / If.body; candidate line 63 is in the function body. JSON review,
diff rendering and checklist all expose the warning without changing staging.

This is a syntactic heuristic, not a control-flow proof. It ignores nested
functions/classes/lambdas and skips multiple True returns or duplicate function
declarations instead of guessing correspondence. Intentional guard-clause
refactors may warn; equally deep branch changes and other return expressions are
not comprehensively analyzed. Baseline text is saved evidence, not authenticated
current source. No code is executed, rewritten, rejected or reindented. Missing
or invalid evidence retains existing unavailable reporting; no warning's absence
proves correctness.

For complete_task, a widened-return warning makes the advisory repair planner
return `manual_review_required` without suggested steps: persistence is no longer
the only known problem. Review matching/missing and empty-task behavior and
fallback returns before planning a repair. This grants no edit permission.
Actual summary: `evaluations/runs/task_manager_persistence_repair_control_flow_review.json`.

Verification: 92/92 broader focused checks passed, including real-Git staging
examples. After planner integration, a 90-test run exposed a malformed trusted
test fixture (an emptied if body); the fixture was corrected and final integration
passed **90/90**. Counts overlap and must not be added. Preserved logs:
`return_scope_regressions.log`, `return_scope_integration_regressions.log`
(initial failure), `return_scope_final_regressions.log`, with readiness JSON.
No full suite, live generation or Task Manager candidate/test/CLI execution ran.
Delivered storage bytes remain unchanged and the repair source remains clean.

Next, review the remaining unittest/CLI validation scope of the delivered feature
before seeking separate execution approval. Do not resume prompt-only repair
trials merely because the warning exists. Independent model implementation
reliability remains unresolved; these changes improve detection and review only.
