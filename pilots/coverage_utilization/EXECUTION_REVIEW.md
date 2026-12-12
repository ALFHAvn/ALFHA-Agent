# Integrated utilization functional review

The proposed Docker job binds the clipping implementation from the first
Qwen3 response, the metrics function from the reviewer-guided correction,
and the exact read-only merger and report pipeline. The [frozen packet](../../evaluations/runs/coverage_utilization_correction_live/execution_review.json)
pins all four files, the source snapshots, the original acceptance manifest,
the grader profile, and the existing digest-pinned Python image.

| File | SHA-256 |
| --- | --- |
| `window_clip.py` | `a169ead1a9a105550b36937ce7d0980e366a5656474b7ea4021a85fa59a999c4` |
| `window_metrics.py` | `548728cb3e6258c30f0ea418f1a252fb79205b73fbc62d77573821cd8064cbf0` |
| `coverage_windows.py` | `c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c` |
| `window_report.py` | `178830e4dd54460c2e02695e08d8c2d12f0d61700812984d6d7046f09c6f28cd` |

Packet SHA-256 is `46e3da2d72ee41de1c23c602e00501a70877ef538c998e8177b1a32898e4ad9c`.
The exact worker program has SHA-256
`8dfb522db61aa497a11ff2610553bcdf107ac1320ec71bd05cf848cad4e5ea54`.

## Proposed scope for one approval

Run **one Docker job** with the **eight original report cases and one
supplemental precision case**. Report the original results out of eight and
the diagnostic separately. The diagnostic expects 9,999 basis points for a
span of 18,014,398,509,481,985 ticks with one idle tick.
See the [unchanged acceptance manifest](acceptance.json) and the
[precision feedback](CORRECTION_REVIEW.md).

The worker retains the existing restricted Python validator and runs each
candidate function in its own restricted namespace. The verified pipeline's
three known imports are resolved by direct function binding. Candidate code
receives no import interface. A trusted observer captures the clipping output,
container freshness and summary contents before and after the metrics call.
The host grades exact types, values and input preservation. Expected results
stay on the host.

Before any candidate call, verify the fixed packet and image, 2 GiB available
RAM and 4 GiB commit headroom, definitive evaluator inventory and all 11 fresh
isolation probes. Verify runtime identity and cleanup using the existing Docker
policy and limits. A failed mandatory check stops the one-time job and preserves
the evidence. The approval expires on completion or abort and allows zero
retries. The new profile's execution entry point is blocked by default.

## Offline verification

The exact worker compiled as text and its hash matched in two separate
Python processes. All 99 focused tests passed, including a trusted pipeline
fixture and synthetic wrong outputs, mutated inputs, aliasing, altered
source hashes and incomplete cleanup. All eleven source snapshots matched,
and staging was empty. The nine candidate calls and fresh isolation probes
remain pending separate approval.

## Approved functional result

One Docker job passed **8/8 original cases** and the separate precision
counterexample. The counterexample returned 9,999 basis points with one idle
tick. Every case passed the intermediate clipping checks, exact report
comparison, freshness observations and input preservation checks.

All 11 fresh isolation probes passed. Runtime identity matched before and
after the job. The final Docker inventory showed zero evaluator containers
and zero ownership conflicts. Authorization expired, default execution was
disabled, all eleven source snapshots matched, and staging was empty.
All 99 focused post-run regressions passed.

The [execution result](../../evaluations/runs/coverage_utilization_correction_live/execution_result.json)
has SHA-256 `b017dea50ed56c40a2ed1fd560bcae9a80f6ed2ed17995f8545ad2ba7564514d`
and preserves per-case values and verification evidence. This is a
reviewer-guided Qwen3 implementation across two files. The original
utilization pilot still contains its baseline implementation.
