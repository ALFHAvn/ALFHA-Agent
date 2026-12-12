# Time-window utilization pilot

This pilot tests whether ALFHA can complete a coordinated two-file change
using the existing coverage merger. The baseline reports coverage only for
windows wholly inside the requested bounds and supplies covered and idle time.
The change must count partially overlapping windows and report utilization in
basis points. The two owned functions are existing implementations, and
the pipeline stays read-only.

| File | Scope |
| --- | --- |
| `window_clip.py` | Replace lines 1–3. Clip inputs to the half-open report bounds, keep nonempty results in order, and preserve input objects. |
| `window_metrics.py` | Replace lines 1–4. Preserve covered and idle time and add floored utilization in basis points with exact integer arithmetic. |
| `coverage_windows.py` | Read-only copy of the tested merger from the delivered coverage checkpoint `5b28794`. |
| `window_report.py` | Read-only pipeline. It clips, merges, and computes the metrics in that order. |

The task (local archive) grants only the listed access and requires changes to
both owned functions in disposable staging. The disposable repository is
`workspace/coverage-utilization-pilot` on `main` at
`ee7e7b5b32a1dd9bb26f18f8e00a618fc05adb2f`. The copied merger's SHA-256 is
`c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c`.

The [acceptance manifest](acceptance.json) fixes eight cases spanning clipping
both ends, boundary-only contact, overlaps, gaps, full coverage, truncation
at one-third, and a range beyond floating-point precision. Each case fixes
both the intermediate clipping result and the final report. Expected results
stay outside the request. Offline preparation independently verified the
expected values by partitioning at endpoints and calculating utilization with
rational arithmetic. Any candidate functional execution needs separate review
and approval.

## Reviewed generation scope

The frozen plan (local archive) is for a
single `qwen3:4b` request with function-focused context, the existing
implementation checklist, and the bounded-direct profile. It requests
`think=false`, caps generation at 4,096 tokens and retains the 180-second
timeout. There are two authorized region replacements under the six-operation
ceiling. The live request uses fresh region IDs. It requires the existing
resource, identity, source and request checks and allows zero retries.

- Frozen plan SHA-256 `09148592013f5eeca24403b958e4300aa96b6607a1a69e899fc532af495367ee`
- Offline preview payload SHA-256 `84a2297b95d5b3448fadc4ec96131f967e62eed68645ad8522a93bad17d1b544`

Offline preview verified the frozen plan and the two enabled regions in one
process. All five focused regression tests passed, including two-file staging,
atomic rejection, read-only scope, and same-process verification. The pilot
and all nine protected project snapshots matched. Temporary staging was empty.

The proposed authorization covers a single generation and isolated review only.
Source delivery and candidate tests each require their own approval.

## Approved generation result

One Qwen3 request completed in **18.72 seconds** with a normal Ollama stop
and 753 generated tokens. Both authorized regions changed in staging using
two of six operations. Both edited files parsed, compiled, preserved their
signatures and passed the existing pure-function policy check. The merger
and pipeline matched their original bytes.

The clipping edit intersects each input with the report bounds and filters
empty intersections. The returned pairs are already ordered by construction,
so its additional `sorted` call is redundant. The metrics edit preserves the
two existing counts and adds the requested key, but computes it with
`int(covered * 10000 / (end - start))`. Python's true division produces a
float before the conversion, violating the explicit exact-integer requirement.
The proposal is incomplete.

A separate arithmetic check used only the formula and trusted numbers. The
largest frozen case yields 9,999 with both formulas, so that case alone would
miss the defect. At 18,014,398,509,481,984 covered ticks in a span one tick
longer, floating division rounds to 10,000 and exact division yields 9,999.
This counterexample is supplemental diagnostic evidence. The original eight
cases are unexecuted and the manifest is unchanged.

The exact [combined diff](../../evaluations/runs/coverage_utilization_live/combined.diff)
and [static findings](../../evaluations/runs/coverage_utilization_live/static_review.json)
are preserved. Candidate snapshot SHA-256 values are
`a169ead1a9a105550b36937ce7d0980e366a5656474b7ea4021a85fa59a999c4`
for `window_clip.py` and
`69a0b3520fd75d9271812f62097ddd9ccac73c927529a07887b51428f6a550cc`
for `window_metrics.py`. The [run closure](../../evaluations/runs/coverage_utilization_live/closure.json)
confirmed authorization expiration, discarded staging and matching pilot and
nine protected source snapshots. All 14 focused post-run regressions passed.
