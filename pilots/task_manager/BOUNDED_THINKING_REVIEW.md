# Bounded thinking: offline review

The two bounded-direct persistence candidates omitted saving; explicit feedback
did not change the candidate bytes. That observation does not prove disabled
thinking caused the defect. A small controlled test can investigate this before
considering another model or more prompting machinery.

The opt-in `bounded-thinking` profile changes only `think=false` to `think=true`
relative to bounded-direct: Qwen3 4B, temperature zero, context 8,192, output cap
4,096 and HTTP timeout 180 seconds remain fixed. Standard/default settings and
bounded-direct behavior are unchanged. No automatic fallback, retry or source
application is introduced. The profile is available only when explicitly selected;
its availability does not authorize a live request.

Both bounded profiles require done=true, done_reason=stop and an integer
eval_count within 0–4,096 before staging. Token-limit completion is rejected even
when content resembles valid JSON. Thinking metadata is retained as untrusted
evidence, never treated as a proposal. Strict JSON, scope checks, six operations
and isolated staging remain in force. The final proposal is still mandatory.
The API's generation count is not an independent thinking-token measurement.
Requesting thinking does not prove that Ollama honored it; report actual metadata.

## Proposed live scope — not authorized

Frozen plan: evaluations/focused_persistence_thinking_plan.json. It contains the
complete proposed request/template and disabled authorization flags. A deterministic
test compares the entire template against the prior plan, permitting only think=true.

One generation-only request, no retries, using the exact source baseline,
correction task description, schema and acceptance from
evaluations/focused_persistence_correction_plan.json. The only intended request
difference is think=true. Use the same verified model identity and mutable whole
complete_task function at storage.py lines 55–61; main.py stays read-only.
Compare against the preserved bounded-direct correction (7.984 seconds,
valid edit, missing save), without rerunning that request.

Require fresh generation RAM/commit readiness (4/10 GiB), source/model/request
identity and completion checks. Stop on any mandatory failure. Preserve exact
response, candidate hash/diff, timings, token counts and independent missing-save
assessment. Expire authorization and discard staging on every exit. No generated
code/tests, Docker jobs or source changes are included. A semantic improvement
would still require separately approved functional validation, and one result
would not establish repeatable reliability.

The output cap may be consumed by reasoning before a final proposal appears, or
the request may time out. Neither event permits staging or automatic retries.
No live compatibility or coding-quality claim is made by mocked tests.

## Actual offline verification

64/64 focused tests passed across generation settings, mocked review/transport
routes and Task Manager preparation. One additional pure plan-invariance test
then passed: **65/65 total executed checks**, not a full regression-suite claim.
The installed Ollama Python request type preserves think=true and the output cap.
Tests reject token-limited responses across all profiles and thinking-only output
without staging; accepted mocked edits preserve original sources and cleanup.

All five protected source snapshots still match; temporary Git staging is empty.
No live generation or candidate execution occurred. Regression readiness passed
with about 2.61–2.62 GiB available RAM and 18.19–18.21 GiB commit headroom. Those
RAM observations do not meet the separate 4 GiB generation screen; no live
readiness is claimed. A future approval cannot bypass a failing fresh screen.
