# Task Manager deadline summary pilot

This disposable Task Manager feature groups pending tasks into overdue, due
today, upcoming and undated. It preserves input order within each group and
reports the earliest upcoming date independently of input order. The trusted
baseline treats every pending task as undated, which matches legacy records
with no date. Qwen3 owns the complete change to
`summarize_deadlines(tasks, today)`. Storage and CLI integration are outside
this task.

The owner plan (local archive) authorizes only `deadline_queue.py`. The
name-generated task (local archive) selects lines 1–5 and binds that selection to
the file hash and disposable pilot's Git commit
`d3d48d4ae1ee645784a1fe5bc116103feb6bce5b`. Readiness and source-snapshot
checks run again at preview. The established Task Manager and delivered
coverage pilots are protected projects.

The [acceptance manifest](acceptance.json) fixes eight cases, including
completed tasks, legacy and null dates, unsorted future dates, leap day,
year rollover, tied dates and nested metadata. An independent calculation
used Python calendar dates to recompute all eight expected outputs. The
manifest remains outside the model request. Actual functional execution needs
its own review and approval.

## Proposed generation scope

The frozen plan (local archive) permits one
`qwen3:4b` response, zero retries and one whole-function replacement in
disposable staging. The bounded-direct profile uses `think=false`, a
4,096-token output cap, the existing 180-second timeout and six-operation
ceiling. The same-process verifier rechecks the source, frozen template,
current request digest and model identity before dispatch.

- Plan SHA-256 `93525c12f784acb46e9ce05689645545f3eaec925d47329f59cc733541723a07`
- Offline preview payload SHA-256 `8fa69fde9c54d3b29387ba84a1b6468bab193c44f100d69e77cec1252782c3b0`

The preview verified the fresh source binding and the frozen request. All
14 focused tests passed, and the three protected snapshots matched with no
temporary staging left. The approval sought here covers generation and
isolated review only. Candidate execution and source delivery remain separate
decisions.

## Approved generation result

One Qwen3 request completed in **17.38 seconds**. Ollama reported a normal
stop after 686 tokens. The proposal staged one authorized edit, kept the
signature intact, and passed parsing, compilation and the existing restricted
policy check.

The function routes pending IDs into the intended four lists, but line 20
calculates `min(upcoming)` over the list of IDs. For the mixed fixed case,
that expression selects `far` while the required earliest date is
`2026-11-25`. This follows from the saved expression and fixture. All eight
functional cases remain unexecuted.

Candidate SHA-256 is
`10e22e9a7e924b1f3db3e77a672bf74fc8ae50bb1b7d128e00ce6e99e37037c4`.
The [exact diff](../../evaluations/runs/deadline_summary_live/combined.diff)
and [static review](../../evaluations/runs/deadline_summary_live/static_review.json)
preserve the defect. The [run closure](../../evaluations/runs/deadline_summary_live/closure.json)
confirmed expiration, empty staging, and matching pilot and protected source
snapshots. All 24 focused post-run regressions passed.
