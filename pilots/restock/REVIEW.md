# Replenishment planner: one unfamiliar whole-function coding request

Preparation only, 2026-11-02. No live request, candidate execution or application.
Receipt trials remain stopped; this is a separate small pure implementation task.

## Useful capability and fixed ownership

Implement `plan_restock(items)` to turn stock records into a purchase-replenishment
plan. Inputs are already valid, with nonnegative integer stock, target, unit_cents
and arbitrary string sku. The trusted baseline provides only the function signature,
docstring and NotImplementedError. No solution or reference implementation is sent.

The model owns all local computations and every output container:

| Required output | Independent rule |
| --- | --- |
| shortages | Fresh list of fresh {sku, units} dictionaries, positive max(target-stock,0) only |
| Record order / identity | Input order; repeated SKUs remain distinct; exact original sku string |
| total_units | Sum of positive shortages, including zero-price records |
| cost_cents | Sum of each shortage times its own unit_cents |
| Empty / sufficient input | Exactly shortages=[], total_units=0, cost_cents=0 |
| Preservation | No mutation of list, records or nested metadata; no input/output record aliasing |
| Types / scope | Exact three outer keys, exact two inner keys, integers rather than bool/float; no unrelated additions |

The independent acceptance file has eight fixed cases: empty, sufficient, exact
stock, one Unicode/whitespace SKU, mixed prices with nested metadata, duplicate
SKU records, zero-cost shortages and zero target. The mixed case requires5units/
43cents; duplicate SKUs require separate2/1units and19cents. Expected answers are
not sent to the model and cannot be rewritten by its checklist. Functional results
remain unexecuted until a separately authorized exact-candidate evaluation exists.
Freshness/alias observations would also need independent runtime evidence, not just
JSON equality. No new worker or security binding is implemented in preparation.

## Exact generation scope for separate approval

- Exactly ONE Qwen3:4b request, no retries/corrections, unchanged default model.
- Immutable expected installed digest:
  `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
- Exact messages/schema/options/source in frozen plan (local archive).
  SHA256 `c94c2438cbeedd56415c45e529731d9be60bb30d4ebd67f1c1a6182e062ab57f`.
- Full request (local archive), [independent acceptance](acceptance.json).
- Disposable source: [local path redacted], clean main
  baseline120508399d7a704d0439ab1da9d876bd8d6ddf7c. Only restock.py lines1-3
  whole-function region may change in disposable staging; README is read-only.
- Existing function-focused v3 line arrays and untrusted implementation checklist;
  strict validation/atomic staging, six-operation ceiling, no repair or extra files.
- Bounded-direct think=false/output4096/context8192/temp0, HTTP180seconds.
  Existing generation4GiB RAM/10GiB commit checks and all source/model/completion
  verification stay mandatory. Failures abort without retry, approval expires.
- No generated code/tests, Docker jobs, execution-policy changes or source application.
  Expected load is one local model inference plus brief static Git review, serialized
  under existing workload controls. Duration and resource stability are unmeasured
  for this task; do not infer a bound from pricing/receipt timings.

Normal same-context launch ONLY after explicit approval, from project root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/restock/task.json --plan evaluations/restock_plan.json --plan-sha256 'c94c2438cbeedd56415c45e529731d9be60bb30d4ebd67f1c1a6182e062ab57f' --generate --model-digest '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
```

Fresh typed confirmation must use that process's current payload hash. Preserve
response, exact candidate hashes, diff, latency/token/load metrics and errors.
Evaluate proposal/applicability, parsing/compilation and every owned computation/
return separately. Static plausibility is not functional success. Do not auto-pass
merely because JSON or Python compiles. Stop after one attempt whatever the result.

## Actual preparation checks

88/88 focused deterministic preparation/review tests passed in0.200s after readiness,
with workload exclusion. New coverage pins task/acceptance identities, exact region,
read-only README, fixed cases, explicit ownership and disabled execution. Existing
review checks cover evidence/forged acceptance/static failures. No full-suite rerun.
Normal same-process CLI preview passed with zero requests. New source plus all six
protected project snapshots unchanged; temporary Git staging empty. Preview report
and preparation evidence retained under evaluations/runs/restock_preparation_*.
An initial offline helper was invoked as a file and failed root imports before
writing a fixture; the module invocation from project root succeeded. This was
preparation, not a live model attempt or retry. No production code/policy changed.

Approval requested: one generation-only request above. Not functional execution,
source application, another receipt correction, or a standing generation permit.

## Actual approved generation: 2026-11-04

Exactly one Qwen3 request completed, with no retries or corrections, in22.578s.
One valid applicable region edit used1/6 operations; no rejected edits or recorded
resource/model/source/transport/completion failures. All mandatory gates passed.
Candidate source SHA256:
`1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112`.
Native report SHA256:
`0f7adad9200cf3aebb5bd8b7edf2722d0a37dca2015884332ca7cb279bc68527`.
Saved report, full response/diff/metrics and exact text snapshots are retained as
`evaluations/runs/restock_native_report.json` and `restock_candidate_*.txt`.

Independent static review found the complete original signature and final return,
new shortages list, per-item max(target-stock,0), positive-shortage branch, new
sku/units dictionary, append in input order, total unit addition and per-record
shortage*unit_cents cost addition. The final dictionary has exactly the three
required keys. No imports/helpers/module extras/input writes/sorting/deduplication
were observed. README is byte-identical. Parsing and compilation without execution
passed. The EXISTING restricted pure Python policy accepted the exact source with
no diagnostics; no policy or authorized execution identity was changed.

This is a statically complete candidate, not a functionally completed feature.
All eight independent vectors remain UNEXECUTED. Aliasing/freshness and input
preservation have not been runtime-tested. The model checklist repeated edit
commands six times under required_operations; existing review warned about this.
Those are not six actual calls, and neither its prose nor compilation determines
functional task success.

Ollama reports load13.181s, prompt0.545s/1197tokens, generation8.637s/615tokens,
done=true/reason=stop with no thinking text. TTFT/thinking-token count unavailable.
No timeout/truncation was recorded; below4096output cap. Settings remain unchanged.

Authorization expired; default live execution disabled; original source and all
six protected project snapshots unchanged; temporary Git staging empty. No code/
tests/Docker execution or source application occurred.88/88 focused post-generation
checks passed in0.299s under resource readiness/workload exclusion. No full suite.
An offline evidence helper initially used a wrong import path and stopped before
writes; correcting that helper did not resend a model request.

Next: review the smallest exact-hash binding to the EXISTING pure worker and fixed
eight-vector host grader. Separate approval is needed before changing accepted
execution identities or running candidate code. Preserve the extra freshness/
alias requirements: ordinary JSON equality alone cannot prove distinct objects.
Do not claim those checks passed or weaken them to fit an existing report field.
No new generation or candidate execution is currently approved. No automatic
source application or default-model changes are proposed.

## Functional outcome after separate approval

2026-11-04: the exact candidate passed8/8 independently graded Docker vectors and
all fresh output/input-preservation checks, after11/11 fresh mandatory probes.
No retry, repair, model request or source application. All authority expired,
defaults blocked, sources unchanged, inventories/staging clean.86/86 focused post
regressions passed. [Functional results](FUNCTIONAL_RESULTS.md) supersede preparation's
unexecuted status while preserving it as history. This is one supervised generated
implementation validated on eight cases, not general reliability. Next delivery
review is source-only and requires separate approval before application.
