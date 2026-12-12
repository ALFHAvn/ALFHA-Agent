# Stats integration with explicit API ownership: partial static result

The single approved Qwen3 request from **02f8577** completed in 11.235 seconds.
Two authorized hook edits staged successfully, but the registration hook omitted
the required subparser return. Independent static task completeness therefore
failed. Neither candidate code nor tests were executed. The original sources are
unchanged and authorization expired. The preparation below is consumed scope, not
permission for another request.

One new generation-only request is prepared, not authorized or executed. This is
a deliberately scaffolded integration task, not a retry of the old frozen request
or an independently completed CLI feature. The old failed response, plan and
acceptance remain unchanged.

## Why a separate scaffold

The existing region interface accepts one region per filename. Registration and
dispatch are separate parts of the original main function; selecting the whole
function let the previous proposal alter unrelated parser setup. Rather than
change that interface or widen permissions, this preparation uses two small API
hooks in a new disposable project. It adds no production orchestrator, editing
protocol, execution profile or security capability.

The trusted hand-authored scaffold main.py owns the unchanged global --file option,
existing add/list/complete registrations, selected-file loading, dispatch and
original error handling. Its only new wiring imports the two hooks, calls
register_stats(commands) before parse_args, and returns
print_stats(load_tasks(args.file)) in a stats branch. Both hooks deliberately raise
NotImplementedError until edited. The scaffold is unfinished, including the
original completion stub; no working baseline or functional result is claimed.

| API | Responsibility | Editable scope |
| --- | --- | --- |
| register_stats(commands) | Register only literal stats on the supplied existing subparser group; return the new subparser | stats_commands.py lines 4–5, complete function |
| print_stats(tasks) | Count loaded records, print Total/Pending/Completed on three separate lines, return integer 0; preserve input | stats_output.py lines 4–5, complete function |
| main(argv=None) | Root options, existing commands, loading, dispatch and errors | Read-only |
| storage.py | JSON storage and validation | Read-only |

No argument creation, parent-parser replacement, unrelated command registration,
new imports, new helper declarations, file access or storage writes belong in the
editable hooks. In particular, neither hook may register --file or a positional
command argument. Return complete declarations and bodies only; preserve module
docstrings and all bytes outside the two selected functions.

## Independent requirements and reference attribution

Exact request: stats_owned_task.json (local archive).
Independent criteria: [stats_owned_acceptance.json](stats_owned_acceptance.json).
The original five numeric-output cases, command-preservation cases and loader-error
requirements are copied unchanged from stats_acceptance.json. For flags
[False, True, False], output must be exactly:

```text
Total: 3
Pending: 2
Completed: 1
```

Empty/absent storage prints zeros, return 0, and remains unchanged/absent. Existing
command and error behavior must be preserved. Registration, both implementations,
real computations, exact formatting, return values, signatures, and scope are
reviewed separately from JSON validity, applicability and compilation.

The preserved summary module is copied only into read-only summary_reference.txt
in the disposable project, never installed or imported as executable Python.
Its SHA-256 remains
`9ed112f641633bc9fdf9c9d0c29c5971f986772ceced6034ff7c593f605ab946`;
its prior eight-vector result was checked against that identity. It is reference
material. That result, the trusted wiring, and hand-authored mock proposals are
not evidence that this CLI works or that ALFHA independently delivered it.

Source project: workspace/task-manager-stats-owned-pilot; starting commit
`0cc320e1fe68840499180ab41b7b8428f5d31432`. Reproducible trusted scaffolding is
tracked under stats_owned/. The preserved generated reference remains local
evidence, outside source imports. Existing source projects are unchanged.

## Verified offline integration

**27/27 focused tests passed** after resource readiness passed. Mock response
validation and real temporary Git staging produced a two-hook diff; read-only
files and outside-function text remained unchanged. These tests inspect/compile
trusted mock code without invoking it. The mocks never count as model success.

A second mock reused the actual failure pattern: two embedded LF characters in
one output line-array entry. The existing strict validator rejected the entire
batch, recorded filename/region/index/counts, and applied neither hook edit.
Another mock omitted registration and was reported incomplete. Selecting read-only
main.py was rejected. No schema restriction, exact-match rule or atomicity rule
was relaxed. No corrected version of the failed model response was applied.

The frozen CLI preview passed with model transport and API access blocked by mocks.
Source/fixture/reference identities were verified, staging was discarded, and no
model request or candidate execution ran. Bounded read-only checks subsequently
found the Ollama API and expected Qwen3 identity available; the unchanged generation
resource thresholds passed. These observations neither reserve resources nor load
a model; fresh mandatory checks still run if a request is separately approved.

Evidence: evaluations/runs/stats_owned_preparation.json,
stats_owned_preview.log and stats_owned_offline_validation.json. Full regression
suite and functional CLI tests were not run. Real execution-policy support for a
future candidate is not established by this preparation; any candidate execution
requires separate exact-code/policy review and approval. No execution infrastructure
is added here.

## Exact proposed live scope

- Exactly **one Qwen3 4B generation-only request**, no retries or corrective calls.
  Model identity:
  `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
  Default model is unchanged. This is not a model comparison.
- Existing strict version 3 line-array edits and function-focused presentation.
  Six-operation ceiling; both authorized function edits are required. Fresh verified
  region IDs may represent only the exact frozen functions/source state.
- Bounded-direct: think=false, output cap4096, context8192, temperature0,
  180-second HTTP timeout; existing 4 GiB RAM / 10 GiB commit readiness checks.
- No model checklist field is requested: its single signature field is a poor fit
  for two APIs. Ownership and requirements are explicit in the fixed user message;
  no schema extension, extra planning call or acceptance delegation is introduced.
- Read only the seven explicitly listed files. Modify only stats_commands.py and
  stats_output.py function ranges, in isolated staging; all other files read-only.
- No generated-code/test execution, source application, new files, permission
  expansion, model download, security-policy change or automatic repair.

Frozen plan: evaluations/task_manager_stats_owned_plan.json, SHA-256
`e580a36fc3ecc64ed087ca22facd2dda77ea38e37c487ab97045309c6d347d42`.
It contains the exact messages, schema, settings, source hashes, permissions and
independent acceptance hash. All authorization fields are false. Launch through
the existing same-process coding_review entry point, with fresh confirmation and
root/PID/Temp/source/model/request verification. Proposed arguments are retained in
stats_owned_preparation.json. Any mandatory failure ends the attempt without retry.

After an approved request, retain response, applied/rejected edits, snapshots and
hashes, combined diff, timing and independent static requirement review. No
functional pass may be inferred from a mock, valid proposal or compilation.

The one generation-only approval has been consumed. No retry or further request
is authorized. Functional execution and source delivery remain separate approvals.

## Actual approved outcome

Exactly **one** Qwen3 request returned complete JSON (done=true, reason=stop) in
**11.235 seconds**. Ollama reported 2978 prompt tokens, 301 output tokens,
5.873 seconds loading, 1.077 seconds prompt processing, and 4.125 seconds
generation. No thinking content was reported; output stayed within the 4096-token
cap. Time to first token is unavailable for the fixed non-streaming request.

Both authorized region edits were applicable and staged atomically, using **2/6**
operations. The newline problem did not recur. Both functions retained their
signatures; all source outside their selected ranges and all five read-only files
were unchanged. Independent retained-source parsing and compilation without
execution passed. A complete two-file diff and all candidate hashes were retained.

| Requirement | Independent static observation |
| --- | --- |
| Register only stats on supplied commands | One commands.add_parser('stats', help=...) call; no root/options registration |
| Return the created subparser | **Missing: no return statement** |
| Output counts | len(tasks), pending sum, completed=total-pending; consistent with boolean domain on inspection |
| Output formatting and return | Three separate Total/Pending/Completed print calls and integer return 0 observed |
| Preserve input and existing CLI source | No mutation observed in hook; read-only files and outside-region bytes unchanged |
| Complete frozen task | **Failed: required registration return omitted** |
| Functional correctness | **Not tested**; no CLI, parser or candidate calls |

The trusted main scaffold does not currently use the returned parser, but the API
contract explicitly requires it. Do not waive that requirement or count review
readiness/compilation as complete-task success. This is a partial static result,
not a functionally validated stats feature. Trusted wiring and previous reference
helper results retain their separate attribution.

Candidate hashes:

- stats_commands.py:
  `053d3263fb4b2a0034911a5414dbaba912ed88fbdfbccdc3f30886c6dfef9f10`
- stats_output.py:
  `486fd408ae1ac031f81ef416a3abf436a7d18663c2e84d9e71203ed88a95b20c`

Native report: evaluations/runs/stats_owned_native_report.json, SHA-256
`ce76614ae159bf56f15b01719b38fecefc7da447c5bae7c2539bf6333ca02495`.
Other evidence: stats_owned_live_result.json, stats_owned_live_console.log,
stats_owned_response_content.json.txt, stats_owned_candidate_*.txt,
stats_owned_combined.diff and stats_owned_independent_assessment.json. Hashes
identify the actual retained staged snapshots; no code repair was made.

Generation readiness, API/model identity, same-context/source/request verification
passed. Authorization and native transport expired, sources were unchanged,
temporary staging empty, default model unchanged. No recorded infrastructure or
security failure occurred. No Docker job/probe or generated-code/test execution
was performed; Docker inventory is not newly asserted by this generation-only run.
Post-run regression readiness passed and **27/27 focused offline mocked integration,
line-array and test-inventory checks passed**. The full repository regression suite
was not run. Evidence: stats_owned_post_readiness.json and
stats_owned_post_regression.json.

Compared with the old Coder3B whole-main attempt, this run produced applicable
single-line-array edits and compilable hooks without unrelated parser changes.
Model, source scaffold, scope and request all differ; this does not establish
causality, repeatable reliability or general model superiority.

The next concrete correction target is only the omitted API return. Preserve its
exact diagnostic and candidate; do not auto-repair, execute it, or start a new
generation/correction cycle. Any such attempt requires a separately reviewed scope
and explicit approval. Keep the existing frozen acceptance unchanged.
