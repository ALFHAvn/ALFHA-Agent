# Utilization precision correction

The [first proposal](REVIEW.md#approved-generation-result) updated both
authorized functions. The metrics edit uses true division before converting
the result to an integer. With 18,014,398,509,481,984 covered ticks in a span
one tick longer, it gives 10,000 basis points. The exact result is 9,999.
The correction task (local archive) includes this review feedback and
leaves the replacement expression to Qwen3.

## One request with one editable line

- The disposable correction repository is
  `workspace/coverage-utilization-correction-pilot` on `main` at
  `bfc08df8dbfa63b57af8e5b5322047578bf6519e`. It contains exact copies from
  the preserved staging report. The original utilization pilot and first
  attempt remain intact.
- Only `window_metrics.py` line 5, the `utilization_basis_points`
  assignment, is editable. The surrounding function, model-authored clipper,
  coverage merger and report pipeline are read-only. The statement-level
  presentation shows the current line and uses a fresh region ID.
- The frozen plan (local archive)
  uses the same `qwen3:4b` model digest, bounded-direct profile, 180-second
  timeout and six-operation ceiling. The schema allows one region replacement.
  The run applies the existing same-process verification and confirmation,
  resource gates and cleanup checks. It allows zero retries.
- Plan SHA-256 `f94e8a691cf23244ff5913bc85e3d7fb1394bdcfb266d21774decbe30ccce419`
- Offline preview payload SHA-256
  `3f0a692e8376ab913b493be1adb91ddcf68d4e70193482d94709e8d9a97ffae9`

## Independent review

Review will check proposal validity and scope, compilation, one changed
assignment to the existing variable, integer-only floor arithmetic, and
byte preservation outside the selected line. The [eight original acceptance
cases](acceptance.json) remain fixed and unexecuted. The precision
counterexample is supplemental feedback, with the expected value independently
confirmed using an exact rational calculation.

The offline preview confirmed the one-line scope and request settings.
All five focused tests passed, covering line scope, same-process verification,
no-op rejection and read-only files. The correction pilot and ten protected
project snapshots matched after the tests, and temporary staging was empty.

The proposed approval is for one live generation and isolated staging only.
Candidate execution and source delivery require their own approvals.

## Approved correction result

Qwen3 completed one request in **11.25 seconds**, reporting a normal stop
after 447 generated tokens. One accepted operation changed only line 5.
The revised expression uses integer floor division. Its outer `int()`
is redundant and has no effect on the integer result. Independent static
review confirmed that every other line and file matched the correction
baseline, and that the exact arithmetic yields 9,999 for the precision example.
Parsing, compilation without execution and the existing pure-function
policy check passed.

The corrected [metrics snapshot](../../evaluations/runs/coverage_utilization_correction_live/window_metrics.py.candidate.txt)
has SHA-256 `548728cb3e6258c30f0ea418f1a252fb79205b73fbc62d77573821cd8064cbf0`.
The prior Qwen3 clipper and read-only pipeline and merger retained their hashes.
The [diff](../../evaluations/runs/coverage_utilization_correction_live/combined.diff),
[static review](../../evaluations/runs/coverage_utilization_correction_live/static_review.json)
and [run closure](../../evaluations/runs/coverage_utilization_correction_live/closure.json)
record the exact change and verification. The one-use authorization expired,
temporary staging was discarded, and the correction pilot and ten protected
source snapshots matched. All 14 focused post-run regressions passed.

This is a successful reviewer-guided static correction. Integrated functional
checks, including the eight original cases, remain pending separate execution
approval.
