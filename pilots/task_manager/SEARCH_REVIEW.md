# Task Manager title search — one generation request proposed

The first separately approved CLI invocation was rejected at confirmation with
zero model requests. It was not retried. See SEARCH_CONFIRMATION_ABORT.md and
evaluations/task_manager_search_fresh_plan.json for the corrected display review;
the original task/template and this historical plan remain unchanged.

A later freshly approved invocation sent one request and returned a valid edit
with an extra global --search. Static task acceptance failed; no execution followed.
See SEARCH_RESULT.md for exact evidence and a separately proposed feedback request.

Goal: make the existing CLI more useful by adding list --search TEXT, rather than
another abstract coding benchmark. Preparation only; no model or candidate ran.

## Requirement and independent acceptance

Add optional --search TEXT only to list. Match a substring of titles using
str.lower() on title and query; do not match IDs or trim the query. An empty query
matches every title. --search with --pending uses AND. Preserve order, original
title spacing, [ ]/[x] ID title formatting, plain list, add, complete, --file,
main(argv=None), error messages and return codes. Listing must not create or
rewrite storage. Empty/absent/no-match storage returns0 with no list output.

Frozen host acceptance: search_acceptance.json, SHA256
`3e8648cca08f5a382f217839f64a0a4834ee528a96201934c8d34eb953c0a7b1`.
Nine new independent cases cover mixed-case title matching (including an ID that
matches while its title does not), pending composition, literal query spaces,
empty query, no matches, empty/absent storage, invalid storage shape and preserved
add behavior. The add oracle checks a real UUID-format stdout ID against persisted
state, exactly one appended task and preserved existing data; it does not assume
a particular random UUID. Eight existing pending-list cases/nine calls remain
unchanged and byte-pinned. Combined future scope is 17 cases/18 calls, not executed.
No new worker/grade implementation or execution policy is proposed in this step.

Static review must separately check complete main signature, list-local argument
registration, both predicates, unchanged formatting/branches and authorized scope.
A valid proposal or syntactically correct filter does not establish functionality.
Expected answers and case fixtures are not included in model context.

## Source safety and provenance

The existing workspace/task-manager-pending-pilot has an intentional uncommitted
main.py change. The established guard rejected making it an authorized edit target.
It was not bypassed, reset or committed. Failure evidence remains in
evaluations/runs/task_manager_search_dirty_guard.json.

Instead, a new owned workspace/task-manager-search-pilot repository was prepared
from exact effective bytes of the four original project files and committed as
a clean baseline. This creates separate history; it does not change original
history or apply any model proposal. Hash comparisons and original snapshots passed.
The retained baseline remains available for the proposed review, not a leftover
staging checkout. Main baseline hash:
`7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1`.
Storage baseline hash:
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
These are existing reviewed implementations, not fresh model successes.

Only main.py lines8–36, the entire main function, may change in isolated staging.
storage.py is read-only context. README/test files remain outside model scope;
README's earlier task instructions are stale. Actual storage completion is already
implemented and the task says so. All original files and the original dirty state
remain untouched. The new source baseline was not executed during preparation.

## Exact proposed invocation and scope

Task file: pilots/task_manager/search_task.json, SHA256
`0618a9d394472d3bf2f8cd3fd0199b4ec5acc998baaea54846a4df9ec95925f2`.
Frozen full template/source identity: evaluations/task_manager_search_plan.json,
SHA256 `aaf20aedc994de8fbaa8d7ceba2cbcde2fb43aa145ae7e35375073eda5765914`.

Use the practical coding_review command, not a new benchmark runner:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_task.json --model qwen2.5-coder:3b-instruct-q4_K_M
```

The preview above was verified with live API construction blocked. After separate
approval, add --generate and --model-digest with the pinned expected digest:
`f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225`.
The trusted caller must reverify plan/task/command hashes, clean source snapshot,
model and all mandatory readiness before dispatch. Reuse the matching frozen
template with fresh region IDs only; inspect the new full preview before providing
the exact generate-one CURRENT_PAYLOAD_DIGEST confirmation. Changed source/scope
cannot silently inherit this approval. Saved task/plan files are data, not grants.

Exactly one Coder 3B generation-only response: bounded-direct, think=false,
context8192, output4096, temperature0, HTTP180 seconds, six operations. Preserve
generation readiness 4 GiB RAM/10 GiB commit. No retries, correction prompts,
imports/new files, generated tests, execution, source application, default-model
changes or expanded permissions. Stop on any mandatory failure and preserve evidence.

Independently inspect the result against every requirement, report rejected/partial
work and retain exact candidate hashes, response, timing, diff and diagnostics.
Expire authority and verify originals/copy unchanged and staging discarded.
Functional execution, new exact-candidate bindings and source application require
their own reviews and approvals after an actual candidate exists.

## Actual offline verification

**17/17 focused tests passed**: five frozen-task/acceptance checks plus twelve
mocked practical-command checks. A fresh offline template matched source identities.
The actual command's preview-only smoke exited0 with zero model requests and live
API construction explicitly blocked. All five prior protected projects remained
unchanged, the clean copy matched its snapshot and temporary staging was empty.
No new generation, candidate/test execution or Docker probes. No full-suite or
fresh baseline functional result is claimed. Existing dirty-file protection is intact.

Evidence: evaluations/runs/task_manager_search_preparation.json,
task_manager_search_tests.log, task_manager_search_test_status.json,
task_manager_search_cli_preview.txt and task_manager_search_cli_preview_status.json.
