# Order pricing: unfamiliar whole-function task

## Approved one-use generation: completed

The separately approved request completed on 2026-11-01 in **20.5 seconds**,
one accepted operation out of six, no rejected edits, retry or generation/staging
errors. Qwen3 returned the complete fifteen-line function, including all local
computations and final dictionary; the baseline supplied only a declaration,
docstring and unimplemented raise. This is a generated whole-function candidate,
not yet a functionally validated feature or delivered source change.

Candidate pricing.py SHA-256:
`90a8f14bc1e55e41f03b4cf20bd873a4ce6438b47ffc5bd221ff03b3dfcfe840`.
Exact response, request/model/resource checks, checklist and staged diff are
preserved in `evaluations/runs/order_quote_native_report.json`, SHA-256
`a6f34270cbe9032ef6c4327564ce09c320f220833ce87679a8d5a5f0e5e8a604`.
Exact candidates are preserved as `order_quote_candidate_*.txt`; independent
inspection and closure are in `order_quote_generation_closure.json`.

Independent static review verified the original signature, a single complete
function/return, exact five keys, quantity and line-total sums, capped discount,
discounted-subtotal shipping condition and final addition. No input writes or
unauthorized helpers/imports/top-level statements were observed. README is byte-
unchanged. Parsing, compilation without execution and the existing restricted
Python policy passed. These observations are not proof of functional correctness:
**all twelve fixed functional vectors remain unexecuted**.

The untrusted checklist describes discount behavior imprecisely ("only if requested
discount <= subtotal"); the actual code uses min and statically matches the cap
requirement. The model's prose does not replace independent expectations.

Ollama reported load 9.336 seconds, prompt processing 0.505 seconds / 1,302 tokens,
generation 10.478 seconds / 804 tokens, normal stop, no thinking text. The 4,096-token
cap was not reached. First-token latency and thinking-token count were unavailable.

Fresh resource/model/source/request and completion checks passed. Authorization
expired, default live generation and candidate execution remain disabled, original
and protected source snapshots are unchanged, and temporary staging is empty.
No candidate code/tests, Docker jobs or source application occurred. **63/63**
post-generation focused mocked/static regressions passed; no full-suite rerun is
claimed. Logs and resource observations are retained under
`evaluations/runs/order_quote_post_regressions.log` and `order_quote_post_readiness.json`.

Next review the smallest exact-candidate binding for the existing pure worker and
fixed twelve-vector host grader. No additional generation is needed. Do not modify
candidate bytes, expected answers or the permitted Python subset; obtain separate
approval before changing accepted execution identities or running the candidate.
The original generation scope below is retained for audit, not reusable authority.

## Frozen request and actual preparation evidence

Plan: evaluations/order_quote_plan.json (local archive),
SHA-256 `b8d3402aaef337db256a7ac85a96c7d5ae662df9788b916c35cf7b285194d9dd`.
It contains the exact normalized messages/schema/options, source snapshot and
independently pinned acceptance data. Fresh region IDs must match that template.
The disposable source is `[local path redacted]`,
clean main commit `059f20ab0cfeae4ab1443116b785b34ccd6dcfb7`. Its initial commit
contains only trusted stub/README preparation, not model-generated implementation.
The clean accepted Task Manager checkpoint and previous protected projects are
also pinned against unintended changes.

Normal preview-only entry point, from the ALFHA root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/order_quote/task.json --plan evaluations/order_quote_plan.json --plan-sha256 b8d3402aaef337db256a7ac85a96c7d5ae662df9788b916c35cf7b285194d9dd
```

Same-context verification and this ordinary CLI preview passed, without a model
request. Original/protected source states are unchanged and staging is empty.
The initial focused compatibility run passed 81/83 tests, with two errors in new
test setup: an unsupported presentation spelling and a repeated unchanged fixture
commit. Both were corrected without changing runtime behavior; the original log
is retained. All 80 unchanged compatibility tests passed in that run. The corrected
targeted run passed 6/6 checks in 16.054 seconds, covering all three new fixture
tests plus active test inventory. No full regression-suite rerun is claimed.

Mock staging deliberately includes a semantically incomplete constant result to
show that valid edits/compilation cannot establish pricing correctness. No mock or
candidate function was invoked. Evidence is retained in
`evaluations/runs/order_quote_preparation_regressions.log`,
`order_quote_corrected_regressions.log`, `order_quote_preparation_result.json`
and `order_quote_cli_preview.log`. Preparation used the existing review components;
no runtime, execution policy, model default or permission controls changed.

The Task Manager completion feature is delivered and checkpointed. This next task
uses a separate disposable project because it tests a different domain, not another
presentation of a previously failed Task Manager requirement. It is a small feature
exercise, not a general-reliability benchmark or a model comparison.

## Ownership and independent requirements

The model owns the entire `price_order(lines, discount_cents, shipping_cents,
free_shipping_cents)` function in pricing.py: declaration, local initialization,
all computations, conditional shipping and final result. The baseline is a
three-line unimplemented stub; it supplies no computational solution or final return.
README is read-only. Only this complete function is editable in isolated staging.

The exact task description and scope are in task.json (local archive). Required work:

1. Sum quantities and unit-price-times-quantity across all lines.
2. Cap the applied discount at the subtotal and compute the discounted subtotal.
3. Charge shipping only when units are positive and the discounted subtotal is
   below the free-shipping threshold; equality qualifies for free shipping.
4. Return exactly five integer fields: units, subtotal_cents, applied discount_cents,
   charged shipping_cents and total_cents. Total is discounted subtotal plus shipping.
5. Preserve input records. No sorting/deduplication, helpers, imports, CLI or I/O.

Inputs are already valid nonnegative integers and dictionaries; malformed-input
validation is outside scope. Currency is integer cents, without rounding or floats.
Zero-quantity records do not constitute positive units. Zero-priced positive units
can still incur shipping. The shipping comparison must use the discounted amount.
These requirements deliberately exercise missing computations/returns and edge-case
confusion seen in earlier work, while making API ownership explicit.

## Fixed acceptance and distinct claims

[acceptance.json](acceptance.json) contains twelve manually fixed expected vectors:
empty order, empty with requested discount, multiple lines, exact free-shipping
boundary, discount crossing that boundary, oversized discount, zero threshold,
only-zero-quantity records, zero-priced positive units, repeated lines, just-below
threshold and zero shipping fee. All inputs must remain deeply unchanged; results
must have exactly the five keys and actual integer values rather than Booleans.
Expected outputs and grading decisions are independent of any model checklist.

Static review checks function identity/signature, parsing/compilation without
execution, preservation of read-only/outside bytes, absence of the scaffold and
unauthorized additions, and presence of a return. It can identify omissions but
does not prove arithmetic or control-flow correctness. A valid staged proposal is
not complete-task success. Functional results remain unexecuted until separately
authorized Docker jobs actually pass.

Use the existing restricted pure-Python worker and host-side grader where the
preserved candidate is supported. Do not extend policy or register this task for
execution during preparation. A future exact-candidate execution scope would be
one job containing twelve vectors, with current limits and eleven fresh isolation
probes, subject to separate review and approval after generation.

## Proposed generation scope

Exactly one fresh Qwen3 4B bounded-direct request: think=false, output cap 4,096,
context 8,192, temperature zero, HTTP timeout 180 seconds, six-operation ceiling.
Use existing function-focused presentation and concise untrusted checklist, strict
version 3 line arrays, exact region IDs, atomic validation, same-context CLI,
current source/model identity checks and 4 GiB RAM / 10 GiB commit-headroom gate.
No corrective generation, retries, candidate code/tests or source application.
Preserve exact request/response, latency, completion status, edit diagnostics,
diff and candidate hashes; discard staging and recheck original/protected sources.

The initial stub is trusted preparation, not a model implementation or working
pricing feature. Mock proposals and fixture checks are infrastructure observations,
not independent ALFHA successes. No change to the interactive agent, default model,
operation ceiling, Docker policy or automatic source-application boundary is needed.
