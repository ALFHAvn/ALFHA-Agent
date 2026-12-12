# Review evidence and task acceptance

The bounded time-report candidate at `fc6e444` had valid JSON, two staged edits,
passing AST checks and correct generated tests. Its implementation still inserted
an extra space in every result. Review readiness was never task correctness.

## What the interactive workflow now reports

Every new interactive report adds `review_assessment`; existing fields and
`ready_for_human_review` remain compatible. The console displays it before the diff:

| Assessment | Meaning |
| --- | --- |
| Structural readiness | Recorded validation, source/cleanup and error flags permit review; historical flags are not reverified |
| Selected test-contract status | Not assessed unless explicitly supplied; whole expected/actual test AST comparison only |
| Implementation correctness | Not verified |
| Human task acceptance | Not recorded |
| Application authorized | Always false |

No model response, embedded report field or test match can turn this assessment
into human approval. It records no approval decision and provides no apply API.
Even selected test-contract success is not an implementation check or execution.

## Offline comparison with owner-supplied expected tests

Reopen a saved interactive `report.json` and explicitly select a contract:

```powershell
.venv\Scripts\python.exe -B -m review_report "[local path redacted]" --test-contract test_duration.py "[local path redacted]"
```

Expected tests must be supplied by the owner/caller independently of the candidate.
The tool cannot authenticate their provenance: selecting the candidate's own tests
as the expected source would only compare that text with itself. Expected tests
embedded in a report are ignored. A candidate test filename must be an exact,
authorized read/modify path with a retained text snapshot and matching recorded
SHA-256. Traversal, readonly paths, missing/inconsistent hashes, duplicate contract
names, malformed expected source and oversized input fail closed. No stored source
or expected-file path is followed automatically; only the two explicit CLI inputs
are opened. Original project files are neither read nor changed by the assessment.

The existing static contract diagnostics explain missing assertions, wrong
operators, unexpected code or AST differences. Whitespace/quote formatting alone
does not change the test AST. Actual unparseable tests fail the comparison. All
candidate and expected source remains data; neither is imported, compiled or run.
Output includes the hashes of both compared texts.

Contracts cover only the selected test files. They cannot prove those tests are
sufficient, that the implementation passes them, or that the task is complete.
Human inspection remains required. The known extra-space bug is **not** fixed or
automatically detected by this generic report change. It remains preserved in the
candidate, illustrating why matching generated tests must not be labeled success.

Default report inspection exits 0 on successful inspection. With explicit test
contracts it exits 2 if any selected contract fails; malformed inputs also exit 2.
Exit 0 is not task acceptance or permission. Saved reports remain untrusted data;
even self-consistent candidate hashes do not authenticate their author or freshness.
The tool does not reverify historic source state or recover any execution authority.

The viewer now also displays retained rejected-operation errors and diagnostics,
excluding repeated raw model responses. Output escapes terminal control characters.
It writes nothing unless the caller explicitly redirects its output, and never
changes the original report, model settings, permission scope or candidate bytes.

## Next workflow decision

Keep bounded-direct experimental and standard generation unchanged. Use this
assessment to inspect a proposal and mark unresolved requirements for human review.
Do not repeat a live experiment merely because this reporting changed. The next
safe design step is a separate, byte-bound human acceptance record specification,
with replay/staleness and concurrent-write requirements, before implementing any
source-application path. This assessment itself is not that approval mechanism.

## Actual verification — 2026-10-24

**68/68 focused regressions passed in 181.274 seconds**, including ten new
assessment/CLI tests and existing interactive, resource, pilot and generation
checks. Readiness passed before tests; all model responses were mocked and Git
workspaces were disposable. No full-suite rerun is claimed for this milestone.

An offline demonstration used a copy of the exact preserved bounded-direct
candidate report, with expected tests authored from the fixed task requirements.
It reported `ready_for_review`, `passed_selected_files`, implementation
`not_verified`, human acceptance `not_recorded` and application authorization
false. The original report hash was checked unchanged. The CLI exit code was 0
for that successful inspection, not for task completion. The known extra space
remains in the candidate; neither source file was run, repaired or applied.

Local evidence: `evaluations/runs/review_acceptance_tests.log`,
`review_acceptance_test_readiness.json`, `review_acceptance_saved_demo.json` and
`review_acceptance_demo_output.txt`. The original benchmark/candidate evidence
remains separate and untouched. No generation, Docker execution, source application,
default-model change or permission expansion occurred.

Current source-reverification limitation: the historical disposable pilot source
directory is absent on 2026-10-24. Its removal cause is unknown; it was not rebuilt
or deleted by this milestone. Current source integrity is therefore **unavailable**,
not passing. Candidate report snapshots and tracked fixture hashes remain intact,
and no current `alfha-git-*` staging remains. The offline demonstration never
required access to that source directory. `review_acceptance_closure_v2.json`
records this distinction; the first `review_acceptance_closure.json` is retained
as an incomplete hash-check attempt, not valid source-integrity evidence. A future
live task needs fresh preparation and approval, not revival of the historical plan.
## Readable saved diff

Use the selected saved report without reopening its source repository:

```powershell
.venv\Scripts\python.exe -B -m review_report report.json --diff
```

This displays the saved diff line by line and recomputes the evidence assessment.
Both saved-report views include the recorded task description, per-file scope and
required changed files, so the implementation can be compared with the request.
Missing requirements remain explicitly unavailable. These fields are untrusted
saved context, not authenticated owner input or permission. They are displayed
with terminal controls escaped; no embedded source paths are followed. Compare
exact output formatting, including whitespace, independently of generated tests.
It omits full candidate snapshots and raw model reasoning. Terminal control and
nonprintable characters are escaped; literal backslash-n sequences are preserved.
The displayed diff is untrusted saved content, not freshly verified source state.
The default JSON view remains unchanged. `--test-contract FILE EXPECTED_FILE`
works with either view; a selected-contract mismatch still exits 2. Exit 0 does
not mean implementation correctness, human acceptance or permission to apply.

Validation: 15/15 focused acceptance/report tests passed, including five new
diff-view tests. No model, candidate execution or source application ran.

Requirements-context follow-up: 18/18 focused tests passed, including three new
cases for visible requirements, missing/malformed context and display-only
handling of embedded instructions. An offline view of the preserved failed pilot
shows its original request alongside the unchanged colon-space bug. This is a
review aid, not automated behavior verification or an improved model score.

## Advisory Python integration notes

Saved-report views include bounded AST inspection of retained final Python
snapshots whose hashes match the report. Notes flag functions nested under a
same-named function, and direct calls to functions in another authorized snapshot
with no apparent local binding. These can expose accidental indentation or
missing imports. They do not check persistence or general functional behavior.

These are advisory heuristics, not Python name-resolution or security validation.
Intentional closures and dynamic bindings can produce misleading notes. The broad
binding scan and wildcard-import suppression leave false negatives. No notes
does not mean correctness. Parsing/hashing/size problems are marked unavailable.
Limits are 256,000 UTF-8 bytes and 10,000 AST nodes per file; recursion failures
remain unavailable. No compilation or execution occurs.

Only final snapshots are inspected; rejected proposals are never reconstructed.
The failed Task Manager report therefore retains unchanged baseline code, not an
invented candidate with new warnings. Embedded diagnostic claims cannot override
recomputed notes. No source paths are followed or candidate modules imported.

Validation: 30/30 focused tests passed: nine new AST-note tests, 18 report/acceptance
tests and three saved-report compatibility tests. No full-suite or live improvement
is claimed. Local evidence: `evaluations/runs/python_review_notes_readiness.json`
and `evaluations/runs/python_review_notes_tests.log`.

### Saved public API scope comparison

When a report includes `inspected_files`, advisory Python review also compares
the saved baseline's direct public synchronous/asynchronous function declarations
with the hash-checked candidate AST. Missing module-level definitions produce
`missing_top_level_public_function` notes, including line numbers for any same-name
definitions found below module scope. Both saved-report renderers expose these
notes without changing staging, acceptance, exit codes or permissions.

The saved baseline is not authenticated or a fresh source observation; its digest
is reported for consistency. Missing/oversized/unparseable baseline evidence is
marked unavailable/incomplete. Existing limits apply. No embedded source paths
are followed. Aliases, re-exports, conditional declarations and dynamic bindings
may be valid APIs but are not proven equivalent to baseline declarations by this
narrow check. Signatures, return values, persistence, classes and execution safety
are not verified. A preserved public function can still be wrong.

Offline replay of the retained scaffold attempt reports `complete_task` missing
from module scope and its nested definition at line 55. The test module remains
unavailable for AST review due to its original IndentationError; it is not repaired.
The exact saved request/response and candidates remain unchanged.

49/49 focused regressions passed (14 Python-note, 18 acceptance/report and 17
Task Manager preparation tests). Full suite not run. No generation or candidate
execution occurred. Evidence: `evaluations/runs/public_api_review_tests.log` and
`evaluations/runs/task_manager_scaffold_public_api_review.json`.

## Concise saved review checklist

```powershell
.venv\Scripts\python.exe -B -m review_report SAVED_REPORT.json --checklist
```

The checklist combines recorded structural readiness, recomputed Python/API
warnings and unavailable evidence, selected exact test contracts, optional
baseline-test preservation, and the recorded task description for human review.
It does not dump candidate snapshots or infer semantic requirements from prose.
Implementation correctness, functional execution and human acceptance remain
separate and unverified. It neither rechecks original source nor restores approval.

To explicitly check Task Manager baseline preservation:

```powershell
.venv\Scripts\python.exe -B -m review_report SAVED_REPORT.json --checklist --preserve-unittest test_storage.py pilots/task_manager/test_storage.py --allow-test-import test_storage.py storage complete_task
```

Use a standard saved review report, not a wrapper containing a `review` object.
Each baseline file is explicitly chosen by the caller and read with a 256,000-byte
limit. Candidate text must have matching retained SHA256 and recorded read/modify
scope. These consistency checks do not authenticate historical permissions.
No baseline/import selection is taken from embedded report claims. Duplicate
selections and import allowances for unselected files fail. The underlying
preservation checker rejects duplicate/invalid allowances and unsupported changes.
Imports are only AST data; the command does not import the candidate.

`--test-contract` retains the existing exact whole-test-AST comparison, separately
from preservation. `--diff` and `--checklist` are mutually exclusive. Preservation
flags require `--checklist`. Exit 2 means a selected test contract/preservation
check failed or required input is invalid; exit 0 is successful inspection only,
not a passing task, safe execution or permission to apply. Existing report/diff
behavior and live-controller policies remain unchanged.

Offline replay of the latest preserved Task Manager result shows `not_ready`,
missing top-level `complete_task`, and failed test preservation. Its implementation
and functional behavior remain unverified. The checklist does not repair it.
58/58 focused regressions passed, including nine new checklist tests and existing
AST, report and preparation tests. Full suite not run. Evidence is retained in
`evaluations/runs/review_checklist_tests.log` and
`evaluations/runs/task_manager_scaffold_checklist.json`.

## Explicit findings attached to an exact saved report

Use `--checklist --findings NOTES.json` to show caller-supplied, actionable review
notes alongside recomputed diagnostics. This does not create a correction request
or modify the candidate. There is no automatic notes selection from report data.
The strict JSON input schema is:

```json
{
  "version": 1,
  "report_sha256": "CANONICAL_SAVED_REPORT_DIGEST",
  "findings": [{
    "filename": "storage.py",
    "line": 65,
    "problem": "Updated task is not persisted.",
    "requested_change": "Save the changed task list before reporting success."
  }]
}
```

The digest uses existing `selected_regions._digest(report)` canonical JSON, not
raw file bytes: sorted keys, ASCII escaping, no NaN/infinity, SHA256. Reformatting
the same JSON does not change it; changes to report content do. Each note must
target a hash-consistent candidate snapshot with recorded read/modify scope and an
in-bounds integer line number. Paths are labels; no source path is followed.
Inputs are bounded to 65,536 bytes, 1–20 notes, 2,000 UTF-8 bytes per nonempty
problem/change field and existing candidate limits. Unknown fields, duplicate JSON
keys, malformed JSON, changed reports and inconsistent hashes fail closed.

This is consistency binding, not authentication of the author, report or semantic
accuracy. It performs no fresh source observation. Rewriting both a report and its
digest can produce a different consistent artifact; that does not create approval.
All note text is untrusted display data, JSON escaped at output. No path, command,
permission or instruction embedded in it is executed. Generation, execution and
application permissions remain false. Loading notes does not record human
acceptance or resolve findings.

Prepared example for the retained failed Task Manager proposal:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/task_manager_scope_saved_review.json --checklist --findings evaluations/runs/task_manager_scope_review_findings.json
```

This explicitly selected standard report contains the same retained candidate,
extracted without modifications from its result wrapper. Six assistant-authored
static findings identify persistence, imports, after-state assertions, temporary
storage, unknown-field preservation and invalid-JSON coverage. These are not user
approval or proof of execution. The original result remains untouched. A separate
`task_manager_scope_findings_checklist.json` also includes the explicitly selected
baseline preservation review, which remains failed. Exit 0 for successful notes
inspection does not mean a task passed; selected failed contracts still exit 2.

48/48 focused findings, report/acceptance and AST regressions passed. Full suite
not run. Evidence: `evaluations/runs/review_findings_final_tests.log`. No live
generation, candidate execution or source changes occurred.

## Readable saved-report summary

`review_report --summary` provides a short developer-facing entrypoint without
printing complete snapshots or the diff. It recomputes the existing checklist,
compares hash-checked retained candidates against saved baseline text, and lists
recorded file scope, changes, requirement/contract statuses, warnings and blockers.
It ignores embedded summaries, verdicts and grants. No source path stored in the
report is followed; source freshness and historical cleanup claims are not rechecked.

```powershell
.venv\Scripts\python.exe -B -m review_report "[local path redacted]" --summary
```

For the retained Task Manager failure, explicit owner selection is still required:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/task_manager_persistence_repair_saved_review.json --summary --task-manager-requirements
```

That example reports revision required, names the changed storage file, shows
1/6 recorded operations and exposes the missing-save and widened-return warnings.
It does not execute or repair the candidate. Task-specific checks are not inferred
from file names or embedded report flags. Existing explicit test-contract,
preservation and findings selections also work with summary mode.

Summary, diff and checklist are mutually exclusive views. Default detailed JSON
and diff behavior remain unchanged. Selected requirement/contract/preservation
failures retain exit 2. Otherwise exit 0 indicates inspection completed, **not**
task success, correct behavior, authenticated evidence or approval. File integrity
issues remain prominent in the summary. Missing baseline text means changes are
unknown, not assumed applied. Unscoped snapshots and missing/mismatched candidate
hashes are explicitly marked. Scope is recorded data, never new authorization.

Untrusted text is JSON-escaped. File display is capped at twenty entries, notes at
ten, and long text is explicitly marked as truncated. All file identities are
checked even when display is capped; full diagnostics remain in --checklist and
the saved report. Inspect --diff before accepting any change. Functional
correctness and human acceptance stay unverified; no generation, execution,
source application or audit decision is performed by summary inspection.

97/97 focused review/CLI/checklist/planning regressions passed under readiness,
including seven new summary tests. They cover changed/unchanged/missing/unscoped
snapshots, hash mismatches, ignored claims/paths, no file access or input mutation,
readable selected diagnostics, terminal escaping, truncation, exclusive views and
existing contract exit behavior. No full suite repeated for this display-only
change; the prior full result remains 805/805. Log:
`evaluations/runs/review_summary_regressions.log`. Actual retained example:
`task_manager_failed_repair_summary.txt`. Sources and native execution permissions
remain unchanged; no candidate, CLI, Docker job or live model ran in this step.

## Whole-function replacement diagnostics

Saved region reports now receive advisory shape diagnostics even when their final
Python snapshot fails AST parsing. `whole_function_body_fragment` explains the
observed mistake of supplying an indented body for a whole module-level function;
`whole_function_definition_indented` distinguishes a complete definition supplied
at the wrong indentation; `whole_function_definition_missing` covers a removed or
renamed direct definition. Intentional API changes still need human review.

The check requires a hash-checked candidate, a saved baseline matching its manifest
hash, explicit recorded read/modify scope, and internally consistent old lines,
range, offset and target hash. It only maps an exact, unique, undecorated top-level
function range, with unchanged surrounding bytes. Body-only, decorated/nested and
broad selections are not inferred. Missing/inconsistent evidence is reported as
unavailable; it does not create a shape claim. Six-region, text and AST limits apply.
Saved hashes establish internal consistency, not source authenticity or permission.

No wrapper insertion, dedent, edit, retry, execution or readiness change occurs.
The first-line classification is advisory; matching a function name does not prove
signature, branch preservation or behavior. Original AST errors remain visible.
Existing saved-report summary, diff and checklist views recompute these notes.

Actual retained example, without following its embedded source path:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/task_manager_pending_implementation_live_review.json --summary
```

It now names the missing whole-function scope for main.py lines 8–33. The source
report remains SHA-256
`0df1df1576e7a70a5408d0871902d09d93fe801c37f51ea7e8c8a72840ac21ee`.
Derived advisory/summary are retained at
`evaluations/runs/pending_function_shape_advisory.json` and
`pending_function_shape_summary.txt`.

105/105 focused advisory/review/checklist/planning regressions passed, including
eight new shape tests. Cases include invalid body fragments, indented definitions,
complete/decorated replacements, body-only scope, intentional rename, malformed
identity/ranges, changes outside scope, bounds, legacy compatibility, no input
mutation/file access and rendering. No full-suite repeat, model request, generated
code execution, source application or security-policy change. This improves
diagnostics; model coding reliability has not been remeasured.
