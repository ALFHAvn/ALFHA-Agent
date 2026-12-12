# Receipt Coder request: refreshed offline preparation

Prepared 2026-11-02 after the launch diagnostic correction at 2ea0958.
No generation or execution authorization is active. The previous approval expired
on abort; no automatic relaunch is permitted.

## Frozen scope

New plan: order_receipt_coder_relaunch_plan.json (local archive).
SHA256: `a89d757bda279151193b1663f39600e09dba0a7afde6480a33979f08dc27c187`.

Compared with the immutable previous Coder plan, the only changed field is
`command_source_sha256`, pinned to the tested diagnostic-only CLI revision.
Task, messages, model identity, acceptance criteria, source snapshots, six-operation
budget, 180-second timeout and all permissions are unchanged. Historical failures
and the original aborted plan remain untouched.

Proposed future scope remains ONE clean Coder3B response for the original receipt
function, not another Qwen feedback iteration. Only receipt.py lines4-6 may be
replaced in disposable staging. Pricing/import/README stay read-only. No retries,
repair, execution, source application or default-model/policy changes. The current
pure execution worker still rejects the import/dependency call; a good static
candidate would require separately reviewed binding and execution authorization.

## Actual verification

- Normal CLI offline preview passed, including same-process source/template checks.
- Compared all plan fields: only command-source pin changed.
- All six source/protected snapshots matched; temporary Git staging empty.
- Preview handle cancelled/consumed; evidence retained, not a live authorization.
- Existing plan/model-identity check passed (1/1). Initial restricted run could not
  create its temporary Git config; the permitted native run passed. No broad suite
  rerun: previous commit's CLI suite passed43/43; production code is unchanged here.
- Generation readiness currently FAILS: RAM3.35GiB <4GiB; commit18.62GiB >10GiB.
  No settings, thresholds, services or processes changed. No model request ran.

Evidence: `evaluations/runs/order_receipt_coder_relaunch_*` (ignored retained files).
Snapshot readiness is not a sustained-stability guarantee. Do not ask for or use
live approval until resource readiness has been freshly established.

## Exact future command, requiring new explicit approval first

Run from ALFHA root, with these explicit quoted hashes. Use the normal fresh
`generate-one` confirmation in the same process; never pipe an old confirmation.
Do not compute a new hash and treat it as approval, or replay a consumed invocation.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/order_receipt/task.json --model 'qwen2.5-coder:3b-instruct-q4_K_M' --plan evaluations/order_receipt_coder_relaunch_plan.json --plan-sha256 'a89d757bda279151193b1663f39600e09dba0a7afde6480a33979f08dc27c187' --generate --model-digest 'f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225'
```

Offline preview already exercised the same arguments without --generate or
--model-digest. A future safety/readiness failure aborts without retry; preserve
partial evidence and expire authority. Inspect syntax/compilation and complete
API composition separately from proposal validity, with all eight functional
vectors unexecuted until separately authorized.

## Actual approved Coder attempt: 2026-11-02

The separately approved request ran exactly once through the normal frozen-plan
CLI. Fresh generation readiness, installed model identity, source/template checks
and one-use confirmation passed. No retry/corrective request ran.

| Observation | Actual result |
| --- | --- |
| Response duration | 20.438 seconds |
| Proposal/applicability | Valid; one isolated edit, budget1/6, no rejected edits |
| Parsing / compilation without execution | Passed / passed |
| Complete task contract | FAILED |
| Functional vectors | 0 executed; all8 unexecuted |
| Authorization | Expired; default generation remains disabled |
| Source/staging | All six snapshots unchanged; temporary Git staging empty |

Ollama reports load8.560s, prompt0.504s/1533tokens, generation11.200s/1058tokens,
done=true/reason=stop, no thinking text. TTFT/thinking-token count unavailable.
No recorded timeout, truncation, transport, readiness or safety failure. No Docker
job or candidate code/test execution, source application or policy change occurred.

The exact retained replacement added another `from pricing import price_order`
inside the selected function range and kept the function signature/docstring,
then returned `price_order(lines, discount_cents, shipping_cents, free_shipping_cents)`
directly. It never constructs the requested receipt. Static inspection establishes:

- The one dependency call uses the correct four original positional names.
- The return is the dependency dictionary, not a new six-key receipt. The retained
  pricing API has five keys and no order_id/net_cents/shipping_charged, so this is
  a confirmed contract mismatch without executing the candidate or scoring vectors.
- No requested net subtraction or shipping-charge Boolean is constructed.
- The duplicate module import violates the no-extra-imports/function-only contract;
  bytes outside the selected region were nevertheless preserved.

The existing review immediately reported `whole_function_extra_module_statements`.
`offline_review_ready` means inspectable staged text, not task acceptance. The model's
own checklist names receipt fields but contradicts itself by claiming the same
structure as pricing and including out-of-domain negative-input statements. It is
not independent grading evidence. Internal model reasoning remains unknown.

Native report: `evaluations/runs/order_receipt_coder_native_report.json`, SHA256
`15a5e1c0b8cd271bb8b2685e00ad5b450207e2e9046f1f41daf27929549dd1a0`.
Exact receipt SHA256:
`398cad497b79edbc9c4ccbbcff96c62a7df31b09cfd408bdea6a18225d6c0eec`.
Snapshots and full diff/response/checklist/verification evidence are retained under
`order_receipt_coder_candidate_*` and `order_receipt_coder_generation_closure.json`.
An initial offline closure read used a wrong report path and stopped before any
candidate processing; correcting that analysis path did not relaunch generation.

Post-attempt resource-gated static-review regressions: **58/58 passed in0.178s**.
No full-suite result is claimed; production code is unchanged in this milestone.

Comparison: original Qwen receipt request16.594s and approved correction14.188s
both returned the same syntax-invalid receipt implementation. Coder20.438s returned
compilable but requirement-incomplete code. Neither model completed this task;
these observations do not establish superiority or repeatable reliability. Preserve
all three failures and stop receipt generation trials. No execution binding is
warranted for this candidate. Next useful offline work is requirement-to-code
review using the existing diagnostics, especially exact output-contract ownership;
do not hand-repair this draft and report it as an independent model success.
