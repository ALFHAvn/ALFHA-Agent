# Offline request and preservation review

The approved region attempt produced applicable edits but failed the coding task:
the implementation nested another `complete_task` without saving, and the test
candidate removed the baseline scaffolding and did not parse. Preserve that result;
do not repair or retry it automatically.

`task_request.json` is business-only metadata, not a replacement for a historical
plan. It keeps the four-file read scope and two-file modification scope. Protocol
instructions belong in the selected protocol builder, avoiding the previously
recorded version-2 user text versus version-3 system/schema conflict. Its causal
effect on the failed response is unknown.

`task_manager_preparation.business_request(absolute_repository)` validates this
explicit fixture. `proposed_ranges(explicit_source_text)` suggests replacing the
whole top-level function rather than only its stub body (currently storage lines
55–61). The test module selection remains whole-file (1–68), subject to a separate
preservation review. These functions do not grant generation or access authority,
read the proposed repository, or create a live plan.

## Inspecting saved evidence

For a standard saved review report (not a wrapper containing a `review` object):

```powershell
.venv\Scripts\python.exe -B -m task_manager_preparation SAVED_REPORT.json --baseline pilots/task_manager/test_storage.py
```

The caller explicitly selects the original baseline. The command reads bounded
local files, verifies the candidate snapshot against its recorded SHA256, and
recomputes the check. Recorded hashes provide consistency, not authentication.
It never follows source paths inside a report or imports candidate code. JSON
output escapes control characters. Exit 2 means failed or unavailable preservation;
exit 0 means only that this selected structural check passed.

The opt-in `unittest_scaffolding_contract` requires baseline module statements,
classes, setup, existing tests and order to retain their AST structure. It permits
appended undecorated `test_` methods and explicitly selected import additions;
this Task Manager command permits only `from storage import complete_task`.
Duplicates, rebinding baseline names, removed scaffolding, and parse failures are
rejected. Existing whole-AST benchmark contracts and live controllers are unchanged.

This intentionally rejects some legitimate refactors. Comments and formatting
are not protected by AST equality. A new test containing `pass` can satisfy
preservation: coverage, behavior, implementation correctness and runtime safety
are separate questions. No model-generated tests or programs execute here.

## Validation and next decision

60/60 focused deterministic regressions passed, including disposable Git staging
tests, CLI failures, hash mismatches, baseline preservation and legacy contracts.
The earlier focused run passed 57/57 before three saved-review tests were added.
The full suite was not run. Offline review of the preserved response correctly
reported `candidate_parse_error` with six baseline tests identified.

Next: review the proposed whole-function scope and business-only request, then
prepare one frozen preview if useful. A new live request requires separate
approval. Source application and candidate execution remain disabled.

## Frozen follow-up preview (generation not approved)

Prepared at implementation commit `147c98e`:
`evaluations/runs/task_manager_scaffold_preparation.json`.
Plan SHA256: `c4a560ff62619c4e04c3b82ca5bebddf92466ef5dc40cf9bb69a964e8d09c6c7`.
Normalized template SHA256:
`ec1e7efee1cb7eadf170bd7425755108ceb4c92652e46dc15fc5e93545713711`.
The ignored JSON retains the exact system/user messages, schema, source snapshot,
fixture hashes, profile and separate review criteria. It grants no authority.

Proposed scope: one Qwen3 4B bounded-direct request (`think=false`, maximum 4096
output tokens, 180-second timeout), no retry, six-operation ceiling. Read only
the same four files; modify only `storage.py` and `test_storage.py` in isolated
staging. Select storage lines 55–61 and test lines 1–68. Replace-region v3 retains
controller-owned targets, atomic validation and explicit replacement line arrays.
Fresh region IDs may differ; all other normalized template fields must match.
The serialized request is 14,516 bytes; tokenizer count is unavailable. Expected
model identity remains the historical digest and requires fresh API verification
at any separately approved dispatch. Preparation sent no API generation request.

Review requires both changed files, valid AST, intact baseline scaffolding, the
specified implementation behavior and all requested new-test assertions. These
are separate checks: staging readiness or preservation alone is not task success.
Functional correctness remains untested until separately authorized execution.

Preparation cancelled its offline handle. Cancellation deliberately records
source integrity as unknown, so a separate read-only snapshot/content comparison
confirmed no source changes. The first preparation stopped on that unknown value;
the completed plan records the diagnostic. No controller check was weakened.
All four tracked fixture hashes and original source hashes match the historical
plan. No Git staging workspace was created for this data-only preview.

Before dispatch: obtain new explicit approval for one request including fresh IDs,
check clean implementation/source state and exact frozen hashes, then use the
existing one-use confirmation route and fresh memory/API/model/source checks.
No automatic dispatch, candidate execution, source application or renewed
historical authorization is supplied here.

Preview validation: 24/24 focused request/preparation regressions passed under
the resource gate (16.819 seconds); full regression suite not run in this step.
