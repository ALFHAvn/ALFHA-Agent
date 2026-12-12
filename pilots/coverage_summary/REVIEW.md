# Time-window coverage pilot

This task asks ALFHA to implement `summarize_coverage(intervals)` for a
time-window report. The independent checks cover overlapping, touching and
contained intervals, gaps, the final window, exact duration, and preservation
of the original input. The trusted starting file supplies the function
signature and a stub. ALFHA owns the full implementation.

The task (local archive) grants read and modify access only to lines 1–3 of
`coverage_windows.py` in the disposable `workspace/coverage-summary-pilot`
Git repository. Its starting commit is
`7d0817db4004b8533526f26c9ecba6b3d8daeb15`.
The [independent acceptance manifest](acceptance.json) contains eight future
functional cases and fixes the static criteria. The manifest is outside the
model's context. Compilation is a static check.

## One generation request for review

The frozen plan (local archive) uses
`qwen3:4b` with function-focused presentation and the existing implementation
checklist. The bounded-direct profile requests `think=false`, 4,096 output
tokens, and the existing 180-second timeout. The six-operation ceiling and
one-region authorization apply. This experiment uses one request and zero
retries. Its authority covers review-only generation and disposable staging.
Executing any resulting candidate and applying it to the pilot each require
their own approval.

Plan SHA-256 is `09d29ec2e390add78dd06c9dd82c5c427f4a8d005c92eaf47ccd6a597695be1f`.
The previewed payload SHA-256 is `a6991c5d21e6d5268a16be82eb3da49df8219e85adc34f3f036f11a3657a3031`.
The single-process frozen-plan preview verified the exact request and source
state. For an approved live run, use the same frozen-plan command with the
explicit generation flag and digest. The command enforces fresh readiness,
model identity, plan verification and confirmation before dispatch.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/coverage_summary/task.json --plan evaluations/coverage_summary_plan.json --plan-sha256 09d29ec2e390add78dd06c9dd82c5c427f4a8d005c92eaf47ccd6a597695be1f
```

Offline preparation independently recomputed all eight expected results by
enumerating covered integer time units for these small vectors. A later
trusted functional grader must also verify exact output types, nested input
preservation and output freshness.

All 138 focused coding-review, request, staging and region tests passed.
After the run, the new pilot and eight protected pilot snapshots matched and
temporary Git staging was empty.

## Approved generation result

On 2026-11-23 one live Qwen3 request completed in 16.64 seconds. Ollama
reported 7.43 seconds loading, 0.46 seconds processing the prompt and
8.51 seconds generating 648 tokens. It reported a normal stop and zero
thinking characters. The run used the reviewed request template with a fresh
region ID. The live payload SHA-256 was
`66e172ebbce449dfb2705cdc04bbaf928966e658ab2f36e4fe5fba1f76e3b157`.

One valid replacement used one of six operations. Only `coverage_windows.py`
changed in staging, and the full function retained the original signature.
Static review confirmed that the proposed code accumulates maximal windows,
preserves gaps, flushes the final window and sums durations using integer
subtraction. AST parsing, compilation without execution and the existing
restricted Python policy check passed. The eight functional cases are pending.

The exact [candidate snapshot](../../evaluations/runs/coverage_summary_live/coverage_windows.candidate.py.txt)
has SHA-256 `c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c`.
The [full report](../../evaluations/runs/coverage_summary_live/report.json)
preserves the response, checklist and staging diff under SHA-256
`486c5513fc2a8a68c7faee6616e2b3eca531078d87bbb6c956b8ac0059981813`.
The [closure](../../evaluations/runs/coverage_summary_live/closure.json)
confirmed that generation authorization expired, the disposable workspace was
discarded, and original source and protected project snapshots matched.
All 15 focused post-generation transport and confirmation tests passed.

## Docker functional execution review

The [frozen execution packet](../../evaluations/runs/coverage_summary_live/execution_review.json)
pins that same candidate, the eight cases in the acceptance manifest, the
grader profile, and the existing digest-pinned Python image. The packet
SHA-256 is `4e0bb7fdd0e23d1e16dfefd3ebb8ef29daeed872733a3af133e282bac72f20d5`.
The worker program SHA-256 is
`04c4fa9020fa7b2da67d7133afc02c4cfe09a5163d9fed6ee94f946f26f6e7ec`.

The proposed run is one disposable Docker job containing eight calls in
manifest order. Before any candidate execution, verify host readiness at
2 GiB available RAM and 4 GiB commit headroom, the pinned image, evaluator
inventory, the packet and candidate hashes, and all 11 fresh isolation probes.
Verify runtime policy before and after the job. A mandatory verification
failure stops the run and preserves the evidence. The approval expires on
completion or abort. There are zero retries. Candidate execution authority
is absent from the packet and the profile's execution entry point is blocked.

The worker receives only inputs and the reviewed code. A trusted observer
records whether the result dictionary, windows list and inner pairs are
distinct and share no containers with the input. The host compares exact
typed results, order and post-call input contents using the existing grader.
The scope uses the existing Docker resource, filesystem and network limits.
Generation, execution outside Docker and source application are outside
this approval.

Offline verification compiled the worker as text and reproduced the program
hash under two Python hash seeds. All 96 focused tests passed, including
synthetic wrong values, changed inputs, aliased output, missing freshness
evidence and unverified cleanup. The pilot and eight protected snapshots
matched, and staging was empty. All eight real functional cases and the fresh
isolation probes are pending separate execution approval.

## Approved functional result

On 2026-11-23 the preserved Qwen3 candidate passed **8/8** fixed cases in
one Docker job, after **11/11** fresh isolation probes passed. The trusted
grader confirmed exact types and values, unchanged inputs, and fresh
output containers in all eight calls.

| Case | Merged windows | Duration |
| --- | --- | ---: |
| Empty | `[]` | 0 |
| Single | `[[2, 5]]` | 3 |
| Disjoint negative endpoints | `[[-8, -5], [-2, 1], [4, 9]]` | 11 |
| Touching chain | `[[1, 8]]` | 7 |
| Contained then extending | `[[1, 10]]` | 9 |
| Duplicate and equal starts | `[[0, 4]]` | 4 |
| Mixed groups and final window | `[[0, 4], [8, 11], [13, 14]]` | 8 |
| Beyond floating-point precision | `[[9007199254740992, 9007199254740996]]` | 4 |

Runtime identities matched before and after the job. The final inventory
verified zero evaluator containers and zero ownership conflicts. Both ModelHub
containers were present. Authorization expired, default execution was disabled,
all nine source snapshots matched and staging was empty. All 96 focused
post-run tests passed. The [execution evidence](../../evaluations/runs/coverage_summary_live/execution_result.json)
has SHA-256 `edb6008f0a1529a9bdc98f4dc3adfc56d6b8c7dd6ce292e19788353ad0892575`.
The tested candidate is ready for an exact-byte delivery review.
