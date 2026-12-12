# Replenishment summary: one bounded API-composition request

Prepared offline, 2026-11-04. Original delivered project remains clean on
codex/restock-delivered at a398be95f34147c5fe558345c3e7f1b17dbdb10b. Its exact tested
planner is read-only dependency context in a separate disposable integration
fixture; no file is added to or changed in the delivered project.

## Concrete capability question

Can Qwen3 call a known API once and construct the required consumer output, rather
than return the dependency dictionary unchanged or omit requested fields? This is
useful composition work and a known failure area. Receipt trials stay stopped;
this is not a correction loop, reused approval or proof a new prompt will work.

Trusted baseline supplies import, function signature/docstring and an unimplemented
raise only. No solution or failed draft is sent. Exact full request:
task.json (local archive). Ownership is stated directly in its ordinary description:

| Owner | Fixed responsibility |
| --- | --- |
| Read-only plan_restock | All shortages, ordered records, units and per-record cost computation |
| New make_restock_summary | One plan_restock(items) call using original object; bind result and construct NEW summary |
| request_id output | Unchanged input string, including empty/Unicode/whitespace |
| line_count output | len of returned shortages; not units or unique SKU count |
| total_units / cost_cents outputs | Exact planner result fields |
| needs_order output | Boolean returned total_units > 0, including zero-cost positive shortages |

The new dictionary has exactly those five keys. No shortages field, extra imports,
helpers, module statements, input validation, pricing/shortage reimplementation,
I/O, tests or mutations of inputs/planner output. The complete consumer signature
and final return must be present. Existing import remains byte-identical.

Independent [acceptance.json](acceptance.json) contains eight fixed cases using
unchanged expected planner observations from its earlier independently verified
contract. Both consumer and dependency must actually execute in any later approved
integration test; prior planner success cannot substitute a new call observation.
The duplicate-SKU case has line_count2, total_units3, cost19; zero-cost shortages
require needs_orderTrue, units3, cost0. IDs preserve the exact original string.
Expected results/grades are not sent to the model, and its checklist cannot change
them. All eight new consumer vectors are UNEXECUTED.

## Frozen generation-only scope requiring approval

Plan: evaluations/restock_summary_plan.json (local archive).
SHA256 `e15d4c7ede0a73f639faa0c089119d853959f4bcbcb0e1defe389309f151dac0`.
Exact normalized messages, strict schema, source snapshot, acceptance hash and
seven protected snapshots are in this plan; dynamic region IDs must verify against
it in the same process. Default model and interactive controller stay unchanged.

- Exactly ONE Qwen3:4b generation request, no retries or corrective prompt.
- Expected model digest359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
- Disposable source [local path redacted],
  clean main3a530d277fa4c42f7b43fe2a3bbc4afd96f51d36.
- ONLY summary.py lines4-6 whole-function region may change in isolated staging.
  Trusted import, restock.py (tested hash1483d8ba...ea5112) and README are read-only.
- Existing strict v3 line arrays/atomic validation, six-operation ceiling,
  function-focused presentation and untrusted implementation checklist.
- Unchanged bounded-direct think=false/output4096/context8192/temp0, HTTP180s,
  generation4GiB RAM/10GiB commit gates, fresh model/source/completion checks.
- No code/tests, Docker jobs, source application, file/region expansion, downloads
  or security changes. Mandatory failure aborts once and expires approval.

Normal command, ONLY after fresh explicit approval, from ALFHA root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/restock_summary/task.json --plan evaluations/restock_summary_plan.json --plan-sha256 'e15d4c7ede0a73f639faa0c089119d853959f4bcbcb0e1defe389309f151dac0' --generate --model-digest '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
```

Use the fresh same-process generate-one payload confirmation. Preserve exact
response, diff, candidate hashes, request/model/resource/completion evidence and
latency/token metrics. Inspect applicability, parsing, compilation, exact single
call, output construction and scope separately; do not infer task success from
valid JSON or compilation. Independently inspect each output against the table.
Expire approval, preserve unchanged source/protected files and verify staging
cleanup after completion/abort. No automatic repair or another model fallback.

## Existing execution limitation, not bypassed

Current pure worker rejects imports/custom dependency calls. No two-module binding,
AST policy change or execution implementation is prepared. A statically complete
candidate would need a separately reviewed exact-hash integration binding and
separate execution approval. Potential later scope is1job,8consumer+8dependency
calls, actual once-per-call/original-object observation and unchanged inputs/result,
using fixed expectations. Do not create a binding for a failed candidate or claim
functional correctness from static checks. No new runtime infrastructure now.

## Actual preparation checks

89/89 focused deterministic preparation and review checks passed, zero failures/
errors/skips, after resource readiness/workload exclusion. Coverage pins scope,
task/criteria identities and ownership, duplicate/zero-cost expectations and prior
fixed dependency outcomes; it never invokes the copied planner or stub. Existing
review diagnostics and forged-acceptance rejection remain covered. No full suite.
Normal same-context CLI preview passed with zero model requests; sources and all
seven protected projects unchanged, temporary Git staging empty. Trusted fixture
baseline commit contains only stub/README/read-only planner text; it is not a model
success or an additional application. Evidence under evaluations/runs/restock_summary_preparation_*.

Request approval for the ONE generation-only request above. There is no current
live, candidate-execution, source-application or source-checkpoint authorization.

## Actual approved request: rejected before staging, 2026-11-05

Exactly ONE Qwen3 request completed in20.719s. No retry, corrective prompt, repair,
fragment concatenation, candidate execution or source application occurred.
Fresh resource/model/source/request/completion checks passed. Response JSON was
valid, but all THREE replace_region operations reused the same current valid
region ID. The controller correctly rejected the whole batch before staging:
`SafetyError: Unknown, repeated or cross-session region ID`.
Here the recorded IDs establish repeated use, not an unknown or stale ID.
Budget accounting charged3/6; accepted edits0; combined diff empty.

The fragments are not applied candidates and must not be reconstructed as one:

| Proposed operation | Actual retained content | Static observation |
| --- | --- | --- |
| 1 | Declaration, docstring and planner_result assignment | Parses/compiles, but no return |
| 2 | Indented field calculations only | Unexpected indent; no complete function |
| 3 | Indented return dictionary opening/fields | Missing entry commas and closing brace; not a complete replacement |

No final candidate snapshot exists. All eight consumer functional vectors remain
UNEXECUTED. Compilation of the first isolated fragment is not candidate success.
The model checklist also calls items a dict and lacks a valid declaration colon;
those are untrusted prose inconsistencies, not a change to the list-input contract.
There is no basis for a functional execution profile or hand-repaired solution.

Ollama metrics: load8.758s, prompt0.583s/1428tokens, generation11.198s/841tokens,
done=true/reason=stop, no thinking text. Below4096 output cap, no timeout/truncation
or mandatory infrastructure/safety failure recorded. Internal cause of generation
errors is unknown. Do not attribute failure to RAM, model loading or editing
interface without further evidence. The controller's atomic rejection worked.

Native report: evaluations/runs/restock_summary_native_report.json, SHA256
`2eb1dc2f5e775c4305bbc783d05f1c0eee9a79ce4f013c6324ceef34c506a953`.
Full Ollama response/checklist/proposal and resolution are retained unchanged.
Individual unexecuted proposed fragments are saved as
restock_summary_proposed_fragment_1.txt through _3.txt, with separate hashes and
parse observations in restock_summary_generation_closure.json. They are not
repaired, combined, named as executable candidates or counted as successful edits.

Authorization expired; default live generation remains disabled. Independent
postchecks verified the disposable source and all seven protected project snapshots
unchanged, including clean delivered restock checkpoint. Both actual native-launcher
and current-environment temporary Git staging inventories were empty. The CLI's
rejection summary did not establish source integrity by itself; the separate closure
records this later independent observation, without rewriting the original report.

91/91 focused preparation/static-review/repeated-ID/atomic-rejection checks passed
with zero failures/errors/skips after readiness and workload exclusion. No full
suite. Logs: evaluations/runs/restock_summary_post_regressions.log. Production
controller, prompts, schema, fixtures, expected answers and policies are unchanged.

Next offline investigation: current schema permits up to six changes although this
request exposes only one region and prose/controller require each ID once. Review
whether bounding the advertised array by available region count would better match
existing semantics. This is a usability hypothesis, not an established cause or a
reason to relax duplicate rejection, merge fragments, change old plans or send a
new request. No automatic retry/correction loop, model fallback or execution binding.
Any future live request requires a separately frozen plan and fresh approval.

## Prepared comparison with the revised region limit

The new frozen plan (local archive)
has SHA-256 `6204d297c5d64d3388b905d9e01050fd385b8cd58eb6707c7473a8474acdbad8`.
Comparison against the original normalized template verified three differences.
The schema lowers `changes.maxItems` from six to one for the single editable
region. The system instruction states that limit and asks for the complete
replacement in one change. The prompt revision advances from 2 to 3.
The task, acceptance cases, source snapshots, model identity, and generation
settings match the original plan. The original response is the historical baseline.

The normal CLI preview verified the new plan and closed with zero model requests
and empty temporary staging. Evidence is retained in
`evaluations/runs/restock_summary_region_limit_preview.log`. The 53 focused tests
from the preceding schema change cover the new limits and duplicate rejection.

The proposed scope is one fresh Qwen3 generation request after separate approval.
Only the complete function in `summary.py` lines 4–6 is editable in isolated
staging. The existing six-operation ceiling, model and resource checks, and
180-second timeout apply. The scope grants generation only and expires after
the attempt. Candidate execution and source application require separate approval.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/restock_summary/task.json --plan evaluations/restock_summary_region_limit_plan.json --plan-sha256 '6204d297c5d64d3388b905d9e01050fd385b8cd58eb6707c7473a8474acdbad8' --generate --model-digest '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
```

Compare the result against the historical three-fragment rejection. Record
applicability and compilation separately from implementation completeness.
Inspect whether the complete function calls the planner once and constructs the
five required fields. The eight functional cases remain outside this generation
scope. One comparison can show what happened under the revised request but cannot
establish repeatable model reliability or isolate the effect of the schema from
the accompanying system instruction.

## Comparison result on 2026-11-11

| Measure | Original request | Revised request |
| --- | --- | --- |
| Response time | 20.719 s | 15.281 s |
| Proposed operations | 3, all on the same region | 1, on the selected region |
| Temporarily staged edits | 0 | 1 |
| Validation outcome | Atomic rejection before staging | Python parse failure on line 13 |
| Functional cases executed | 0 of 8 | 0 of 8 |

The revised request yielded a single replacement with the required signature,
one `plan_restock(items)` call, and text for all five fields. The first four
dictionary entries lack commas. The parser reports line 13 at the second entry,
following the first missing separator on line 12. Candidate compilation and
functional grading remain unperformed. The candidate was preserved byte for byte.
This pair of runs shows a difference in proposal applicability and the recurrence
of the dictionary separator defect. It cannot isolate the cause of either outcome.

The request completed normally at 648 output tokens with reason `stop`. The
controller charged one of six operations and discarded staging. The source and
seven protected snapshots verified unchanged. Authorization expired after one
request. No candidate execution, source application, or retry occurred.
All 91 focused offline checks passed.

Native report SHA-256
`7f04b0e250c46af047f4d2c3e1f847ef78206af18a26fab9540d5facce4f6296`.
Candidate `summary.py` SHA-256
`0f37074282139070eb70d36275bbc4facf49285b944040eae1dace247b3ec8ba`.
The report, exact candidate snapshots, closure, and regression log are retained
under `evaluations/runs/restock_summary_region_limit_*`.

## Offline syntax comparison

Compared seven saved responses across pricing, replenishment, receipt, and summary.
For every response the decoded Ollama `changes` matched the resolver input. For
the six staged responses, replacing the recorded source range with the supplied
lines reproduced the entire preserved candidate byte for byte. The missing
commas were already absent in the model response. Every response ended with
reason `stop` below the 4,096-token cap.

| Saved response | Static observation |
| --- | --- |
| Qwen3 pricing | Compiles. The multiline five-field dictionary has all four required separators. |
| Qwen3 replenishment | Compiles. The single-line return dictionary has its required separators. |
| Qwen3 receipt and explicit comma feedback | Both omit five required separators. The two staged snapshots are byte-identical. |
| Coder 3B receipt | Compiles. It returns the planner result directly and fails the consumer contract. |
| Qwen3 original summary | Atomic duplicate-region rejection. Its return fragment already omits four separators and the closing brace. |
| Qwen3 revised summary | Stages one replacement. Its return closes the brace but still omits four separators. |

Pricing, replenishment, the two Qwen3 receipt runs, and the original summary
used identical normalized response schemas and generation settings. The
revised summary kept the generation settings and narrowed the region array.
Pricing demonstrates that the same format can carry valid multiline Python
dictionaries. The observations do not identify what prompted the omissions.

The existing preserved-receipt regression passed. It verifies rejection and
preceding-line context while leaving the candidate untouched. Keep the current
validation behavior. Close the summary comparison at two requests and retain
both outcomes. Another generation experiment would need a new question and
fresh approval. No controller change or new execution binding follows from
this review.
