# Scoped coding review

Use the tested region workflow without writing a Python runner. This separate
command does not change main.py, the legacy controller, existing --review modes,
or the default Qwen3 model. It proposes changes in disposable staging and displays
the diff; it cannot execute code/tests or apply edits to original sources.

## 1. Write an explicit task file

Save UTF-8 JSON with request and selections. Example below is a template:
replace the repository, filenames and inclusive line numbers with your actual
project and the complete function you intend to change.

Use [function range discovery](CODING_PLAN.md#finding-whole-function-ranges)
to find eligible ranges in files you explicitly authorize for modification.
If you know the names, [prepare the task directly](CODING_PLAN.md#preparing-a-task-from-function-names).
That command adds an optional `source_binding`. Coding review checks the
recorded Git commit and the hashes for every authorized file before accepting
the ranges for preview. If either changed, prepare a fresh task. Earlier
two-field task files remain supported.

```json
{
  "request": {
    "description": "Describe the required behavior, edge cases and what must remain unchanged. Modify only the selected whole function; do not claim tests ran.",
    "source_repository": "[local path redacted]",
    "authorized_files": {
      "utilities.py": ["read", "modify"],
      "README.md": ["read"]
    },
    "required_changed_files": ["utilities.py"],
    "validation_requirements": {
      "static": true,
      "docker_execution": false
    }
  },
  "selections": [
    {"filename": "utilities.py", "start_line": 10, "end_line": 16}
  ]
}
```

The source must be an existing Git repository. In default mode select an entire
undecorated module-level Python function, including its def and body; no guessed
body ranges. Select one complete function per mutable file, up to six
files/operations. Additional authorized context files are read-only and require no
selection. This default mode is for implementation-only work, not whole-module
rewrites or test-class editing. Existing path/link, text, scope and stale-source
checks still apply. It does not widen ranges or repair invalid proposals.
For an explicitly selected statement or body region, use the opt-in
`--selected-source` mode below. Whole-function mode remains the default. Task files
cannot change presentation or permissions by adding extra fields.

Task files are data, not authority. Extra approval/response fields, duplicate keys,
unsupported validation modes and native-tool policies are rejected. A model can
replace only supplied regions inside isolated staging; the human must still review
whether the proposed code preserves the intended function and satisfies behavior.

## 2. Preview without contacting Ollama

From [local path redacted]

```powershell
.venv\Scripts\python.exe -B -m coding_review my_task.json
```

This is the default: inspect authorized files, display current source/ranges,
exact request and wire hash, preserve a report, cancel the handle. No model
request, candidate execution or source application. Ollama need not be running
for this preparation. Offline resource readiness is still mandatory.

### Select an existing statement or body region explicitly

```powershell
.venv\Scripts\python.exe -B -m coding_review my_task.json --selected-source
```

Use the same task schema with exact, freshly inspected inclusive line ranges.
This exposes the already-supported selected-source presentation without a pilot
runner or frozen plan. It displays the exact replacement lines and authorized
full-file context. It does not infer, widen or repair the range. One selection per
mutable file, the six-operation ceiling, strict v3 line arrays, isolated staging,
resource checks and source freshness remain unchanged. Preview still contacts no
model and executes/applies nothing.

For a function-body selection, require its original indentation and only that
body. Keep a stable signature, setup and return outside the selection when they
already belong to the project; do not copy them into a smaller region. For a whole
function selection, the replacement still needs its complete declaration/body.
The flag supplies scope context, not a scaffold or missing implementation.

When a live request is separately authorized, add `--selected-source` to the same
`--generate --model-digest ...` command described below. The current digest must
be freshly confirmed; preview does not authorize dispatch. A malformed response,
wrong indentation or unauthorized region is not automatically repaired or retried.

Do not combine this flag with `--plan`. A frozen plan must select its own verified
presentation/options; command-line overrides fail before staging. This command
change invalidates old plans' command-source pins. Historical plans/evidence are
not rewritten or resumed; any future planned run needs a freshly reviewed plan
and separate approval. Delivered dirty pilots must never be reset to satisfy old
source pins.

### Write requirements that can be independently checked

Keep the request short enough to identify each owned operation:

| Item | State explicitly |
| --- | --- |
| Ownership | What setup, lookup, validation, API and output already exist outside the edit |
| Change | Which values/state must change and which fields/order must stay intact |
| Side effects | Required persistence/API calls and their order before a success return |
| Returns | Exact success/no-op/missing/error behavior, including propagated exceptions |
| Edge cases | Empty input, unchanged input, duplicate/missing records, boundaries and failures |
| Forbidden work | Read-only files, parser registrations, helpers, imports and unrelated edits |
| Evidence | Independent expected results and which checks are static, executed or not run |

The rename pilot is an example of a small matched-record contract: same-title
success without writing; otherwise title-only update, save the full list, then
return success, with save errors propagated. It passed the fixed Docker cases
and was delivered under separate approvals; see
[rename evidence](../../pilots/task_manager/rename/REVIEW.md). Its CLI/lookup/validation
were trusted scaffolding. Word Counter was an owner-localized repair; allocator
used a trusted API/return scaffold. These small different tasks do not prove that
this presentation caused success or establish general coding reliability.

Use existing project boundaries where possible. If an owner authors new
scaffolding, report that assistance. Keep model checklists separate from fixed
acceptance: shipment named the required computations but still emitted invalid
code. A valid edit, checklist, compilation or static warning-free report never
substitutes for independently authorized functional verification. Do not create
another test framework, automatic correction loop or execution permission from
this authoring guidance.

The CLI addition was checked offline with 135 passing CLI/region/review/inventory
tests, including four new selected-source checks using mocked HTTP and disposable
Git repositories. No live request, candidate invocation, Docker job or source
application ran. Whole-function defaults and frozen-plan guards were tested;
historical plans were left unchanged and their obsolete command pins reject.
This verifies the interface, not live model performance. The full suite was not
rerun for this change.

To preview the explicit installed Coder option:

```powershell
.venv\Scripts\python.exe -B -m coding_review my_task.json --model qwen2.5-coder:3b-instruct-q4_K_M
```

Qwen3 remains the default. No download, preload or automatic fallback. The command
uses function-focused-v1, bounded-direct (think=false, output4096, context8192,
temperature0), a six-operation ceiling and the existing HTTP180-second timeout.
These settings are local to this new entry point; older profile defaults are intact.

## 3. One separately approved live request

For an assistant-driven run, first approve the exact task/source/model scope.
The preview or a saved plan does not authorize a later request. You can inspect
the expected installed digest using this bounded read-only metadata command:

```powershell
(Invoke-RestMethod -Uri http://127.0.0.1:11434/api/tags -TimeoutSec 5).models |
    Select-Object name,digest
```

After approval, the generation command is:

```powershell
.venv\Scripts\python.exe -B -m coding_review my_task.json --model qwen2.5-coder:3b-instruct-q4_K_M --generate --model-digest YOUR_EXPECTED_64_CHARACTER_SHA256
```

Replace the digest placeholder with the reviewed lowercase SHA256 for that exact
tag. --generate without a valid explicit digest fails before opening a review.
The command displays a fresh complete request, then requires typing exactly
`generate-one CURRENT_PAYLOAD_DIGEST`, or cancel. Fresh region IDs mean an old
preview's wire hash is not reusable. Inspect the new source/scope before confirming.
Typing yes, a stale digest, a task-file boolean or an old saved response is not
confirmation. The current digest is also printed alone on a 64-character line;
input starts on a new line to reduce terminal wrapping and transcription risk.
No malformed confirmation is corrected. The existing process-local gate consumes
and expires the attempt on
success, rejection, cancellation or preflight failure. It is not authenticated
human identity against arbitrary same-user Python code.

Unchanged generation readiness (4 GiB available RAM / 10 GiB commit), model digest,
source/request identity and completion verification must pass. One request, no
automatic retry, fallback or corrective generation. No resource threshold change,
application termination, model unloading or Windows configuration change.

## Review and evidence

The recorded staging validation currently checks AST parsing, not compilation.
The separate recomputed Python review now reports parsing and compilation without
execution for each retained hash-checked Python snapshot. Python can parse a return
outside a function while compilation rejects it; do not treat the recorded
ready_for_review flag as compilability or functional correctness. Exact range editing
preserves surrounding bytes, but an oversized multiline replacement can still
change the semantic scope of that unchanged suffix. Inspect the full candidate.

The full report/diff exposes python_review_notes.python_validation; the checklist
exposes python_validation directly. Per-file AST and compilation outcomes remain
separate. Aggregate status is passed_static_only, failed, unavailable or
not_selected (no scoped Python files). Missing snapshots, hash mismatches, existing
size/node limits or compiler failure cannot become a passing result. Embedded
claims are ignored. Compiler errors include the file, diagnostic and source line.

When the task description explicitly calls for `exact integer arithmetic`,
review flags added Python true division (`/` or `/=`) in modified files with a
saved baseline. The note gives the candidate line and explains that later
integer conversion can preserve a rounding error. This advisory checks for
new division expressions. It leaves parsing, compilation and the rest of
the review status intact. The calculation still needs independent acceptance
checks.

Python review also flags a changed assignment that drops a literal-key
`.get()` lookup while reading the same key with brackets. It compares
unambiguous assignments in the same module-level function and points to
the candidate line. Review whether another check guards records without
that key. The advisory does not resolve aliases or prove control flow.

`review_report --summary` says revision required for a definite static failure and
evidence unavailable when compilation evidence is unavailable; --summary and
--checklist return2 in either case. The recorded structural readiness is preserved
alongside the new evidence. Ordinary diff/report display remains an inspection,
not an execution authorization or complete task verdict.

Compilation uses the current interpreter only after hash/size/AST-node checks.
Code objects are discarded without exec, eval, candidate imports or bytecode files;
compiler warnings are suppressed to avoid printing source fragments. Passing does
not establish target-runtime compatibility, resolved imports, allowed execution
policy, sandbox readiness, source freshness or behavior. Underlying staging remains
AST-only for compatibility; a fresh review of compilation evidence is essential
before any separately approved delivery or execution decision.

The CLI summary exposes generation_errors and staging_errors separately and a
combined errors list. A completed model response can still be rejected before
staging, for example when it proposes exactly the current text. Empty generation
errors do not imply that an edit succeeded; inspect status, applied paths and the
saved report. An unchanged replacement is rejected, not counted as completion.

After a returned proposal, inspect the sanitized diff, validation, rejected changes,
missing required changes, errors and budget count. `static_review_ready` is structural
review status, not functional task completion. Functional correctness is always
reported as not_tested. `python_validation_status` summarizes the retained
Python parsing and compilation checks. The saved report gives the per-file
details. `source_integrity` reports the staging source check independently, so
a candidate syntax failure can accompany a verified source snapshot.

Temporary staging is discarded and the report location is printed, including on
preview/cancellation. Exact snapshots and generation evidence remain in the owned
report directory. The file does not grant resume, generation, execution or source
application. No --apply, --execute, arbitrary model or Docker option exists.

Preview exits0; unsuccessful/cancelled generation exits2. Each later invocation is
a new task attempt needing current human authorization, never an automatic retry
of a previously approved experiment. Cancellation does not prove server-side work
was stopped after a transport timeout; existing evidence reports that uncertainty.

## Frozen-plan verification in the same process

Request prompt version2 clarifies that file deletion is prohibited while requested
removal of text inside an authorized selected region is already allowed. This does
not change the response protocol, permissions or edit semantics. Earlier frozen
version1 requests remain historical; they are not silently upgraded or reused.

A pinned plan may explicitly select the existing `legacy` region presentation for
a narrow statement range. The plan, task selection, source hashes and fresh
template must agree; changing presentation alone cannot reuse a different template.
No new edit protocol or CLI flag is added. Without a plan, whole-function behavior
stays the default and partial-function selections still fail. This exposes an
existing exact-range API through the same verified command, not a wider file scope.
Empty replacement text is already supported for a nonempty selected region; it
does not delete a file or authorize any neighboring bytes. No automatic repair or
normalization is introduced. See the [statement correction review](../../pilots/task_manager/SEARCH_STATEMENT_REVIEW.md).

For an explicitly reviewed frozen request, use this same module entry point with
`--plan PLAN.json --plan-sha256 EXPECTED_SHA256`. Run from the project root with
`python -B -m coding_review`; do not invoke a nested verifier script. Preview is
still the default. Add the existing --generate and --model-digest arguments only
after separate live approval. A plan or its digest is data, never an approval.

Planned mode checks the plan, task, command source, acceptance manifest, exact
model, six-operation/one-request/no-retry limits and disabled authorization fields.
It compares the fresh handle's normalized template, including source identities,
permissions, selected ranges and model request, with the frozen template. Protected
source snapshots are also checked when recorded. Verification uses the actual
handle in the CLI process; there is no Temp-directory search, external verifier
process or manually synchronized preview command.

The project root, process ID and resolved review Temp root are captured once and
rechecked before and after the exact confirmation answer. Changed context, frozen
files, source state or request fails closed. The current plan hash and last verified
stage are retained in the saved report's plan_verification field. These consistency
checks do not authenticate human identity against arbitrary same-user Python code.

The existing one-use API still requires the exact fresh `generate-one DIGEST`
answer and then performs its unchanged resource, dependency/model, source/request
and completion checks. Wrong confirmation is not repaired, failed work is not
retried and no source application or candidate execution is added. Legacy calls
without --plan keep their previous behavior and default model.

The bounded [failed-search correction review](../../pilots/task_manager/SEARCH_SINGLE_PROCESS_REVIEW.md)
contains the exact prepared request and proposed command. Its two earlier approvals
expired without model requests; planned mode does not revive them.

## Current limits

Only existing text files and explicitly selected ranges. Ordinary requests require
whole functions; a pinned plan can explicitly select an existing narrower range.
Ranges must be supplied manually; source understanding/planning and semantic acceptance
remain human-reviewed. There is no automatic generated-test execution, runtime
validation or source application. Coder's two small successful functions do not
justify general reliability or switching the default model.

## Correcting CLI scope from review feedback

The same advisory review also flags a literal module-entry guard nested inside a
function. This can reveal copied surrounding module code in a whole-function
replacement even when parsing passes. It is a scope/indentation warning, not proof
of reachability or a runtime failure; intentional uses need human review. No guard
is moved, removed or executed automatically.

The existing saved-report Python review warns when a literal option is registered
on both a root parser and a known subparser. The warning now identifies both parser
variables, function name and registration line lists, and includes a conditional
correction hint. Inspect it in the full report or diff; summary views may truncate
details. The original advisory line remains the child registration for compatibility.
For a command-only requirement, the root registration is the location to review;
retain the required child registration, unrelated global options and other branches.
Duplication can be intentional in other tasks, so this stays advisory.

Explicit owner findings can use the root location and hint through the existing
report-bound findings/checklist interface. These are saved notes, not automatic
edits or correction requests. Reopening them cannot renew authorization. Any later
edit needs fresh source/region identities, current scope and separate generation
approval; neither the diagnostic nor saved line numbers expand permissions.

Both preserved Task Manager search failures are detected at root line 11 and child
line 15. The old correction prompt already prohibited global --search; why the
model repeated it is unknown. That request rebuilt the full function from the
unchanged unsolved baseline, not from the failed candidate. A correction request
must distinguish those inputs: do not ask to delete a failed-candidate line from a
baseline that never contained it. Review the complete replacement against the
same requirements, not just proposal validity or disappearance of a warning.

The feedback improvement passed 64 focused offline tests, including four new
location, preservation, explicit-findings and no-automatic-repair checks. Both
hash-verified failed snapshots were reanalyzed without execution or modification.
This improves diagnostic precision; improved model correction remains unmeasured.

The initial implementation was tested with mocked HTTP and disposable Git only.
No live model request or candidate execution is included in its development.

Actual integration check: **65/65 focused regressions passed**, including twelve
new command tests and existing region/generation/transport compatibility. A real
preview-only smoke check on the unchanged disposable encoder fixture exited0;
live API construction was blocked explicitly, zero model requests occurred and
staging was empty afterward. Test logs, readiness and smoke output are retained
under evaluations/runs/coding_review_command_*. No full-suite or live smoke result
is claimed. Early test failures came from a fixture attempting to call preview
after the one-use API was consumed; the fixture now captures the confirmation
hash beforehand, preserving that production protection.

## Opt-in selected-source presentation (offline builder)

`region_request.build_region_request(..., include_selected_source=True)` adds the
exact `selected_source_lines` and a replacement-scope reminder to each selected
region. Full authorized files remain available as context. This is useful for a
statement or body selection whose enclosing function must not be copied into the
replacement. Lines and indentation are copied from verified source, not inferred
or repaired. Empty replacement semantics and all host-side validation are unchanged.

The option defaults to false, preserves legacy request bytes when omitted, and
does not change the CLI/default presentation or historical frozen plans. A new
frozen plan may explicitly select the boolean `include_selected_source`; the same
option is bound through preview, confirmation and request rebuilding. It creates
no generation authorization. A future live test would require separate approval
and a freshly reviewed request; no existing approved plan silently enables it.
There is no measured model-performance improvement yet.

## Unchanged-region feedback

A version3 replacement that reproduces the selected source is still rejected.
The resolver now records `resolution.diagnostic.code=unchanged_region` with the
authorized filename, line range and region ID. The message explains that the
correction remains unimplemented and no batch edits were applied; it distinguishes
changed replacement lines from task-authorized empty replacement. It does not
echo source text, repair the proposal, broaden permissions or grant a retry.
Malformed arrays and unauthorized IDs retain their own validation errors. Partial
batches remain atomic; a valid first edit cannot survive a later no-op rejection.
This is review feedback only. The one-request workflow does not automatically
send it to a model or issue a corrective request.

## Explicit Task Manager list-only search review

For an owner requirement that `--search` belongs only to `list` in `main.py`:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/statement_feedback_live_result.json --summary --task-manager-search-scope
```

The flag is supported only for summary/checklist and cannot be combined with the
storage-requirement selection. It reuses hash-checked compilation evidence and
existing bounded literal AST observations. A detected root+list registration makes
the selected requirement `needs_revision` (exit2), even when Python compiles.
Missing/inconsistent main.py evidence is unavailable (exit2). It does not infer the
owner requirement from report prose or accept embedded success claims.

Absence of that specific conflict remains human-review-required, including when
the expected registration is missing or too dynamic to inspect. This is a narrow
conflict check, not complete option-placement verification, a functional test or
an execution/application grant. Default summaries retain their existing behavior.
No original report is rewritten and no corrective model request is sent.

## Whole-function replacement with extra module statements

Saved-region review now also flags `whole_function_extra_module_statements` when
a verified whole-function selection is replaced by a function plus module-level
assignments, copied module descriptions, helpers or other statements. Details list
at most20 AST kinds/line locations and record the total count, without echoing
source. Comments and docstrings inside the function do not count as extra module
statements. Existing snapshot/target/hash/size/node and prefix/suffix checks apply.

The check is advisory: it does not infer owner permission for helpers, prove runtime
behavior or rewrite the proposal. In particular, added assignments can override
bindings even when original source bytes outside the selection remain intact.
Independent task acceptance must still check function-only scope and every requested
effect. No automatic repair, generation or execution follows from this diagnostic.

## Opt-in implementation checklist (one response)

A newly reviewed frozen plan may set `implementation_checklist: true`; default
requests and historical plans are unchanged. It asks for a brief plan before code
in the same response, not a separate planning request, retry or multi-agent loop.
The strict response then requires exactly version3, implementation_checklist and
changes. The checklist has exactly these fields:

```json
{
  "signature": "def requested_function(value):",
  "required_operations": ["Identify each required computation and side effect."],
  "expected_behavior": ["Describe required results without claiming execution."],
  "edge_cases": ["Account for the task's boundary cases."],
  "forbidden_changes": ["Preserve every unselected binding and read-only file."],
  "verification_checks": ["State how the proposed code would be checked; no tests ran."]
}
```

Signature is nonempty text; each other field has 1–8 nonempty strings. Every string
is at most300 UTF-8 bytes (the request schema also limits string length). Unknown
fields, wrong types, missing/oversized/empty entries fail before staging. A plan
cannot contain an acceptance object or replace the edit envelope. Normal strict
region validation, atomicity, one-use approval and six-operation ceiling remain.

The full original response and untrusted model checklist are retained separately.
Only version/changes reach the existing stager. Review display always labels the
plan as non-authoritative, ignoring embedded acceptance/permission claims. Model
assertions, coverage statements and proposed checks are never independent grading
criteria, functional results or grants. Field order/instructions do not prove the
model's internal reasoning or that it accounted for every requirement.

Independent owner criteria and source hashes remain frozen outside model output.
Review plan coverage and its consistency with the code separately from actual task
completion. A valid checklist or compilable edit can still fail every important
requirement. No live/default mode is enabled by adding this option.
