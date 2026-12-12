# Receipt consumer: bounded integration preparation

## Approved one-use generation: failed static validation

The separately approved request on 2026-11-01 completed in **16.594 seconds**.
Its version 3 JSON was valid and one replacement was applicable in staging,
budget **1/6**, no rejected operations or transport/generation errors. However,
the returned Python dictionary omitted all five required commas between entries.
AST parsing failed at receipt.py line 16, column 9; the first missing separator
is on preceding line 15. The controller correctly reported static_validation_failed
and discarded staging. No retry, automatic repair, execution or application occurred.

The missing commas are already absent in the decoded model response's new_lines
array, and the saved candidate matches those strings. This is generated Python
syntax failure, not JSON serialization/decoding, edit-target mismatch, file
authorization, budget exhaustion or an observed infrastructure failure.
The leading declaration and trusted import match the baseline, but invalid syntax
prevents AST verification of a complete function or its behavior. Do not infer a
missing declaration or claim requirement completion from plausible-looking lines.

Exact failed receipt.py SHA-256:
`a64d27e8e7b5e6a608dded032cc84a6b6b5de48e73ab335eccd16d62ea694ced`.
Full raw response, checks, checklist, candidate and diff are preserved in
`evaluations/runs/order_receipt_native_report.json`, SHA-256
`d5be17b7f4f3db18fedf017b8b1342b38c8d354fd53adea721dd361051316134`.
Snapshots remain in `order_receipt_candidate_*.txt`; independent failure/source/
authorization closure is `order_receipt_generation_closure.json`. Never alter the
preserved source to manufacture a corrected or executed result.

Ollama reported load 6.681 seconds, prompt 0.601 seconds / 1,531 tokens, generation
9.122 seconds / 692 tokens, normal stop and no thinking text. No token cap or
timeout was reached; first-token latency and thinking-token counts were unavailable.
The untrusted checklist's required_operations repeated replace_region six times;
existing diagnostics warned that edit commands do not account for computations.
Those six claims were not six operations or controller tool calls.

Authorization expired and default live/execution controls remain disabled.
Fresh source-snapshot verification independently confirmed original/protected files,
including pricing and README, unchanged; staging is empty. Compilation of the
invalid consumer was not attempted after parse failure. **All eight functional
vectors remain unexecuted**, not measured functional failures. No Docker job ran.

**64/64 post-run focused mocked/static regressions passed**, including the exact
failed-source hash and existing parsing diagnostics. The new test verifies the
preceding line is shown, no compilation follows parse failure, the saved source
is not repaired, and no correctness claim is inferred. No runtime code or security
policy changed. Logs/readiness are retained under `evaluations/runs/order_receipt_post_*`.

Next prepare one bounded syntax-feedback correction using the preserved failure
and existing diagnostics, then request separate generation approval. Do not retry
automatically or implement an execution binding for this invalid candidate. A
corrected candidate must still satisfy all original requirements; syntax success
alone would not establish integration correctness. The two-module policy limitation
below remains unresolved and must not be bypassed.

The original preparation and approved generation scope below are retained for
audit, not continuing generation authority.

## Practical change and ownership

Add `make_receipt(order_id, lines, discount_cents, shipping_cents,
free_shipping_cents)` as a small consumer of the tested price_order API.
The model owns the entire consumer function: declaration, one dependency call,
net-price computation, six-field new dictionary and return. The trusted import
`from pricing import price_order` is outside the selected function and immutable.
Do not duplicate discount, quantity or shipping rules in the consumer.

Only receipt.py lines 4–6 may be replaced in isolated staging. pricing.py and
README are read-only; the exact previously tested pricing source SHA-256 is
`90a8f14bc1e55e41f03b4cf20bd873a4ce6438b47ffc5bd221ff03b3dfcfe840`.
The consumer must call price_order exactly once on every invocation, including
empty orders, with the four original positional arguments. It must preserve input
records and the returned quote, retain order_id verbatim, and return exactly:

| Receipt field | Required origin |
| --- | --- |
| order_id | Original string, including Unicode/whitespace or empty string |
| units | Quote units |
| net_cents | Quote subtotal_cents minus quote discount_cents |
| shipping_cents | Quote charged shipping |
| total_cents | Quote total |
| shipping_charged | Exact Boolean: quote shipping_cents > 0 |

No imports/helpers/classes, validation, CLI, I/O, rounding or extra fields. This
is a composition task, not a new implementation of the pricing algorithm.

## Sources, exact request and independent criteria

The original delivered pricing project stays clean and untouched. The integration
fixture at `[local path redacted]` contains only
an exact read-only dependency copy, trusted import/stub and README; its initial
trusted fixture commit is `61d4561e0ddb20a1c06ad6b6fdb2f37ecffaf25b` on main.
No existing source repository was edited to add the stub. This small disposable
fixture avoids expanding source permissions or weakening dirty-worktree checks.

The task (local archive) contains the complete exact user description and permissions.
The frozen plan (local archive) contains normalized
messages/schema/options, source identities and pinned independent acceptance data.
Plan SHA-256:
`146db10a7329ee18b50e30f5bbe0ddc12d2404537bb51a83aad86f280ddf5bdb`.

[acceptance.json](acceptance.json) fixes eight cases: ordinary multi-line order,
discount crossing a shipping threshold, capped discount, zero threshold, zero-price
positive units, empty order/ID, positive units with zero shipping fee, and exact
threshold. Unicode/whitespace IDs must remain unchanged. Expected price outputs
come from the previously fixed host manifest, not model plans. They are reference
expectations only: future integration validation must actually invoke both modules,
not replay prior results or substitute a mocked price implementation.

Independent static checks require the exact consumer signature, complete function/
return, one direct price_order call with exact positional argument names, six exact
keys, no duplicated pricing logic or forbidden additions, and byte-identical import/
dependency/README. Parsing/compilation and static call presence do not prove runtime
call count, all-branch coverage or nonmutation. Those remain functional requirements.

## Confirmed validation boundary

The current pure worker rejects ImportFrom and custom calls such as price_order.
Do not silently allow them or misreport successful static staging as execution-policy
acceptance. No new worker or policy changes were implemented during preparation.

After a useful candidate is preserved, review the smallest exact-hash two-module
binding with controlled module materialization, using existing Docker transport and
host grading. It must pin both modules, permit only the trusted import/dependency,
observe exactly one dependency call with original arguments per receipt call,
capture actual returned values/input state and check the quote was not modified.
No arbitrary imports, general custom-call permission, host paths or credentials.
This is a concrete existing-policy limitation, not a justification for a broader
framework. Offline binding implementation and execution need their own approvals.

The possible later functional scope is one Docker job containing eight consumer
calls and eight actual pricing calls (sixteen function invocations), after all
eleven fresh isolation probes and existing resource/security checks. It is not yet
implemented or authorized. No live or functional success is claimed here.

## Actual offline checks and proposed live scope

**6/6 focused checks passed**: mocked whole-function staging preserves the import
and read-only dependency; a mixed unauthorized dependency edit is rejected atomically;
fixed expectations/call contracts and test inventory are consistent. The mock code
was not invoked and does not count as model success. Tests explicitly confirm that
existing pure execution policy rejects the consumer. No full-suite run is claimed.
Frozen same-context verification and the ordinary CLI preview passed. Original and
protected sources remain unchanged, both source fixtures clean and staging empty.
Evidence is retained in `evaluations/runs/order_receipt_preparation_result.json`,
`order_receipt_preparation_regressions.log` and `order_receipt_cli_preview.log`.

Preview only, from the ALFHA project root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/order_receipt/task.json --plan evaluations/order_receipt_plan.json --plan-sha256 146db10a7329ee18b50e30f5bbe0ddc12d2404537bb51a83aad86f280ddf5bdb
```

Proposed approval: exactly one Qwen3 4B generation-only response, function-focused
presentation and untrusted checklist, bounded-direct think=false, output cap 4,096,
context 8,192, temperature zero, six-operation ceiling, HTTP timeout 180 seconds.
Preserve fresh 4 GiB RAM/10 GiB commit-headroom, model/source/request checks and
one-use confirmation. No retries/corrections, code/tests, source application or
permission expansion. Preserve exact response, diff, candidate hashes, diagnostics
and completeness findings; expire scope and discard staging. Existing interactive
controller/default model and security policies remain unchanged.
