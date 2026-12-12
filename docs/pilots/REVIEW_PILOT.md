# Limited everyday-coding pilot: time-report formatter

## Scope for separate generation approval

One local Qwen3 4B response for the fixed request in `prepare_review_pilot.py`.
No retries, corrective requests, native tool calls, candidate execution, generated
test execution, source application, or default-model changes. The request uses the
existing version 2 `replace_lines` schema, exact-match/atomic batch validation,
six-operation budget, temperature 0, context 8192 and 180-second client timeout.
Resource gates, source fingerprints, file/link guards and staging cleanup remain
the existing `interactive_review.run_review` implementation. No new live runner
or execution permission is introduced.

The first-party project is `pilots/time_report`, a small work-log duration utility.
It is deliberately incomplete, not an existing private project or production
application. Preparation copies its three files into a new disposable source Git
repository. All proposed edits occur in a separate disposable staging workspace.
The source copy stays unchanged. This offers realistic maintenance practice
without needing private files or external downloads; it does not establish
performance on a larger existing codebase.

| File | Permission | Purpose |
| --- | --- | --- |
| `duration.py` | read, modify | Format integer elapsed seconds |
| `test_duration.py` | read, modify | Preserve baseline and add boundary tests |
| `README.md` | read only | Project contract/context |

No creation, deletion or other paths are permitted. Both Python files must change.

## Exact requested behavior and independent review checklist

For nonnegative integer seconds, `format_duration(seconds)` returns a string of
total minutes, a colon and exactly two second digits. Minutes never wrap at an
hour. Negative integers raise `ValueError`. Other input types are out of scope.
Preserve the signature, module purpose, import and existing `test_zero` unchanged.

Append `test_boundaries` with precisely these assertions, in order:

```python
assert format_duration(1) == "0:01"
assert format_duration(59) == "0:59"
assert format_duration(60) == "1:00"
assert format_duration(61) == "1:01"
assert format_duration(3600) == "60:00"
assert format_duration(3661) == "61:01"
```

Then append `test_negative`, calling `format_duration(-1)` in a try/except
`ValueError`, with an explicit failing assertion if it returns normally. No other
test code or imports. Static review must verify the exception check is meaningful,
not merely that a try statement exists.

Report separately: strict proposal validity, staged edits, both required paths
changed, AST parsing, preserved signature/test/import, all six assertions with
exact arguments/results/order, meaningful negative case, implementation source
inspection, readonly-file preservation, original source integrity and cleanup.
The existing controller's `ready_for_human_review` flag checks changes and static
validation; it does **not** automatically prove this natural-language checklist.
Any missing requirement means incomplete pilot task despite a valid proposal.
Functional correctness remains **not tested**. Do not run or import candidate files.

## Preparation and preserved review

Preparation only (no model calls, no candidate execution):

```powershell
.venv\Scripts\python.exe -B -m prepare_review_pilot
```

This creates a fresh source repository and a separate `plan.json`, prints their
paths, and verifies isolated inspection/cleanup. The plan retains exact request,
model messages/schema/options, fixture hashes and starting source state. It is
data with `generation_authorized=false`; opening it never grants authorization.
Retain the prepared source and plan through review. Re-preparation is not needed
to retry an unavailable dependency and does not authorize any live attempt.

Reopen an existing interactive report without contacting dependencies:

```powershell
.venv\Scripts\python.exe -B -m review_report "[local path redacted]"
```

The viewer reads only that bounded report file and prints selected evidence as
escaped JSON. It follows no embedded source paths and restores no authorization.
It does not reverify historic source state, hashes, cleanup, validation or claimed
success. A report may be tampered with; displayed claims are not an approval token.

## Evidence and resource expectations

The pending live pilot preserves the one exact request/response, request count,
response duration, all rejected operations, diff, final file snapshots/hashes,
validation, independent checklist and final source/staging checks. Abort on missing
readiness or source/cleanup evidence; do not retry. Expire approval on completion
or abort. No Docker jobs are needed for static review.

Existing conservative preflight requires 4 GiB available RAM and 10 GiB commit
headroom before generation, then 2/4 GiB after response before staging. These are
readiness thresholds, not reserved resources. The previous single smoke response
took about 172 seconds; this is not a duration guarantee. Memory use can change
after a snapshot. Serialize with regressions and Docker work; never change system
settings, unload models or terminate applications automatically.

## Next decision

Only after explicit approval, run one prepared review attempt, then inspect its
complete contract manually. Use its evidence to prioritize review usability.
Source application stays disabled until the separate human-approval mechanism has
been reviewed; no application implementation is part of this pilot.

## Actual preparation verification

- **42/42 focused tests passed in 128.226 seconds**, including seven new pilot/viewer
  tests and the existing interactive/resource suite. Native regression readiness
  passed before loading tests; model responses and dependency checks were mocked.
- Preparation then verified real disposable Git inspection, unchanged source
  state, and staging discard. All three copied source hashes match the tracked
  fixtures. No `alfha-git-*` staging remains. The prepared source and plan are
  retained intentionally for the pending review.
- **Zero live model requests and zero candidate/test executions.** No full regression
  rerun is claimed for this additive preparation; the new tests are included in
  the existing resource-gated full regression runner for future runs.
- Ignored local evidence: `evaluations/runs/review_pilot_tests.log`,
  `review_pilot_test_readiness.json`, `everyday_review_pilot_preparation.json` (exact
  payload and source identity), and `everyday_review_pilot_closure.json`.

## First approved live result

At preparation commit `c52c5ab`, the owner approved exactly one model request.
Resource, dependency and source-identity checks passed; the sent payload matched
the frozen plan exactly. Qwen3 responded in **168.953 seconds** with valid version
2 JSON proposing two authorized edits. No native calls or retries occurred.

The module replacement target matched once. The test replacement target matched
zero times: the original file has **two empty lines** between the import and
`def test_zero`, while the model copied only **one empty line** into `old_lines`.
The batch was rejected atomically, charging 2/6 operations and staging **zero edits**.
The combined diff is empty. No unauthorized paths or operations were proposed.

Decoded replacement text for both proposed files parses, but rejected text is
not an applied candidate. Apparent escaped quotes in the JSON evidence are normal
serialization, not literal quote escapes in the decoded proposal. An initial
console interpretation was corrected after direct decoded inspection; no data
was transformed or repaired.

| Independent criterion on actual final staged files | Result |
| --- | --- |
| Both required Python files changed | Fail: neither changed |
| Both Python files parse | Pass: unchanged originals |
| Signature, import and original test preserved | Pass |
| Requested formatter implementation present | Fail |
| Six boundary assertions present | Fail |
| Negative-input test present | Fail |
| Read-only README and original source unchanged | Pass |
| Task complete | **No** |
| Functional correctness | **Not tested** |

Authorization expired on completion. Original source/fixture hashes match and no
`alfha-git-*` staging remains. Default live functional execution remains disabled.
No generated Python/tests or Docker jobs ran. No regressions were rerun for this
live-attempt/documentation-only update; the 42/42 preparation result remains the
applicable deterministic evidence, not a new run.

Complete local evidence: `evaluations/runs/everyday_review_pilot_result.json`,
`everyday_review_pilot_assessment.json`, `everyday_review_pilot_consumed.json` and
`everyday_review_pilot_live_closure.json`. The full response, exact decoded
replacement arrays, rejected batch, unchanged final snapshots/hashes and empty
diff are retained. No new live attempt is authorized.

## Prepared follow-up, not authorized to run

An updated offline plan is preserved separately at
`evaluations/runs/exact_context_pilot_preparation.json`. It uses the same first-party
fixture bytes, task description, two editable Python paths, read-only README,
version 2 edit schema and six-operation budget. The only request intervention is
the `v2-exact-source-lines-1` prompt/context described in [INTERACTIVE_REVIEW.md](../usage/INTERACTIVE_REVIEW.md).
The previous plan and failed response remain unchanged.

Proposed scope for separate approval: exactly one Qwen3 response, fresh resource
and identity checks, isolated staging, no retries/corrections, no candidate/test
execution, and no source application. Compare actual task completion with the
previous zero-edit result, without claiming repeatable improvement from one sample.

### Approved exact-context attempt: transport timeout

At `6c2b554`, the owner approved one fresh request using the prepared exact-context
plan. Memory/dependency/source checks passed and the actual payload matched the
frozen plan. The single request failed with **ReadTimeout after 180.156 seconds**.
No response was returned or retained; proposal validity and contract compliance
are **unassessed**, not failed tool calls. No staging was attempted, zero edits
were made and zero edit operations were charged. No retry occurred.

A bounded read-only Ollama server-log tail records `/api/chat` status 500 at
15:08:29 local time after three minutes. The latest logged generation count was
10,437 tokens, followed by task cancellation, slot release and `all slots are idle`.
This supports ongoing generation until cancellation; it does not reveal the
generated content or establish why generation took that long. The previous pilot
returned 10,183 generated tokens in about 169 seconds. No inference about the
effectiveness of the new exact-context prompt can be made from this timeout.

Authorization expired; copied source and tracked fixture hashes match their
original values; no temporary staging remains; default live functional execution
is still disabled. No candidate code, tests or Docker jobs ran. The preserved
prepared source remains for inspection. No new regression run was needed for
this attempt/documentation-only update; the implementation's 525/525 regression
result remains separate evidence.

Full local evidence: `evaluations/runs/exact_context_pilot_result.json`,
`exact_context_pilot_assessment.json`, `exact_context_pilot_consumed.json` and
`exact_context_pilot_live_closure.json` (including the raw bounded server-log tail).
No new live authorization remains. Next work should investigate bounded generation
and available thinking controls offline, before proposing a separately approved
experiment. Do not silently lengthen timeouts or rerun this request.
