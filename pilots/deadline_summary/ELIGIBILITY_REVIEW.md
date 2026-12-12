# Deadline eligibility review

Review the inputs to the calculation that produces `earliest_upcoming`.
The rest of the function can satisfy a condition while a second pass over
`tasks` omits it. The original proposal and the correction both compiled.
The table records what their saved source shows at the value-producing
assignment.

| Review question | Original proposal | Correction |
| --- | --- | --- |
| Where does the minimum read dates? | Line 20 reads IDs appended on line 19. The mixed case would give `far`. | Line 20 reads `due_date` values. |
| Where does it exclude completed tasks? | The bucket loop skips completed tasks at lines 8–9. The minimum uses that bucket. | Line 20 starts a new scan of all tasks and omits the guard. |
| Where does it exclude missing and null dates? | Lines 10–11 send these to `undated`, outside the bucket passed to the minimum. | Line 20 checks `task.get('due_date')` before reading the date. |
| Where does it require a date strictly after today? | Lines 14–19 route past and same-day records away from `upcoming`. | Line 20 compares with `> today`. |
| Where does it return `None` if none qualify? | Line 20 handles the empty upcoming bucket. | Line 20 defaults to `None` when the comprehension is empty. A completed future task wrongly makes it nonempty. |

The [initial summary](../../evaluations/runs/deadline_eligibility_review/initial_summary.txt)
and [correction summary](../../evaluations/runs/deadline_eligibility_review/correction_summary.txt)
use the existing report-bound findings mechanism to attach the issue to
line 20 with an actionable requested change. Each report also has its own
[condition map](../../evaluations/runs/deadline_eligibility_review/correction_requirement_map.json)
built through `coding_plan`. Maps retain each requirement for human review.
Swapping the findings between the two reports was rejected in offline
verification. The original report bytes and the
[eight fixed cases](acceptance.json) still match their recorded hashes.

For a future correction, review all five conditions on the actual inputs
to the minimum and check that the list of upcoming IDs stays in input order.
The completed-only case must yield `None`. The tied pending dates case must
ignore the earlier completed task and yield `2026-11-25`. The two proposals
remain incomplete and their functional cases are still unexecuted.

## One follow-up request for approval

The frozen plan (local archive)
uses an exact copy of the latest draft in the disposable eligibility pilot at
`dcf8c5e750dd5430a787bebdfabbbca3bc0aa4b5`. The task (local archive)
asks Qwen3 to account for all five rules in the existing implementation
checklist and replace only line 20 of `deadline_queue.py`. The replacement
itself remains the model's work. The checklist is a model claim for review.

The scope is one Qwen3 4B request with the existing 180-second timeout,
bounded-direct settings, six-operation ceiling, and zero retries. Source
binding and the frozen request passed offline preview. All four focused
tests passed. The five protected source snapshots matched, and staging was
empty. The plan SHA-256 is
`969000bb01788976598ef04ca74c7874cddaef719fa0c52fdc917840ebe6333b`.
The preview payload SHA-256 is
`c9f413a8eb1163f5c2e56b494a2a3da01087647fb5ef46e1a8b0836c33d8d2f1`.

Review will check the exact assignment, all five rules, compilation, and
preservation of surrounding bytes. This approval would cover generation and
disposable staging. The original acceptance manifest stays outside the
request. Candidate execution and source delivery require separate approval.

## Approved follow-up result

The one request completed in 16.14 seconds. It staged one replacement and
preserved every other byte. Compilation and the existing static policy check
passed. The assignment now excludes completed tasks, but replaced the guarded
date lookup with direct access to `task['due_date']`.

Static inspection found two fixed cases that would raise `KeyError` when the
comprehension reaches a pending record without that key. Those cases are
`legacy_missing_and_explicit_null` and `mixed_unsorted_with_nested_metadata`.
The feature remains incomplete and all eight functional cases are unexecuted.

The [diff](../../evaluations/runs/deadline_summary_eligibility_live/combined.diff)
and [static review](../../evaluations/runs/deadline_summary_eligibility_live/static_review.json)
preserve the result. The [run closure](../../evaluations/runs/deadline_summary_eligibility_live/closure.json)
records expired authorization, discarded staging and matching source
snapshots. All 24 focused post-run tests passed.
