# Deadline summary correction

The [original proposal](REVIEW.md#approved-generation-result) groups pending
task IDs by date, but its `min(upcoming)` selects the smallest ID. The
correction task (local archive) gives Qwen3 the observed `far` versus
`2026-11-25` result and asks it to correct the calculation. The request
specifies pending tasks, strictly future dates, missing or null dates, and
the `None` result when no date qualifies. It leaves the replacement
expression to Qwen3.

## Exact scope for one request

- The disposable correction repository is
  `workspace/deadline-summary-correction-pilot` at
  `639dccba5cddf788a1a61a116d2ab650b9f28c1d`. Its only source file
  is an exact copy of the first Qwen3 proposal.
- Only `deadline_queue.py` line 20 is editable. The assignment remains
  `earliest_upcoming`, and the four ID lists, function signature and
  return structure stay outside the selected region.
- The frozen plan (local archive)
  uses the same installed `qwen3:4b` digest, bounded-direct profile, 180-second
  timeout and six-operation ceiling. The request schema allows one region
  replacement. Source binding, readiness, model identity and same-process
  request checks apply before dispatch. There are zero retries.
- Plan SHA-256 `be12013e9c0c67d9d12cabf4daa1f08af0541fd66892d2bdfd1e1abecfb69124`
- Offline preview payload SHA-256
  `b4dcca7e2e9fb1a01fe23115ec95d3650de5cbcb9057511c3a01c1668175a288`

Independent review will check that one applicable replacement computes the
earliest eligible date, that the function compiles, and that every byte
outside the selected assignment is preserved. The [eight original cases](acceptance.json)
remain fixed and unexecuted. The plan binds the original proposal, report
and static finding. The preview verified the source binding and exact
one-line scope. All six focused tests passed, and the correction pilot and
four protected snapshots matched after testing. Temporary staging was empty.

The proposed authorization is for one live generation and isolated staging.
Candidate execution and source application require separate review and approval.

## Approved correction result

The first preflight stopped at 3.33 GiB of available RAM and sent zero
requests. After the host met the existing limits, the approved request ran
once and completed in **9.14 seconds** with a normal Ollama stop. It staged
one line and preserved every other byte. Compilation without execution and
the existing restrictive Python policy passed.

The revised expression takes the minimum future due date, but its filter
omits the completed-task check. Static review of the original cases found
two concrete mismatches. With only completed tasks it selects `2026-11-24`
instead of `None`. With tied pending dates and an earlier completed task,
it selects `2026-11-24` instead of `2026-11-25`. This is a finding from the
saved expression and fixed inputs. The eight functional cases remain
unexecuted.

The [candidate snapshot](../../evaluations/runs/deadline_summary_correction_live/deadline_queue.py.candidate.txt)
has SHA-256 `01dc765a1146edfc14d9f4216402ac5d78af8f8a19c21a27ac14ad6e3dd111ca`.
The [static review](../../evaluations/runs/deadline_summary_correction_live/static_review.json)
and [run closure](../../evaluations/runs/deadline_summary_correction_live/closure.json)
preserve the failure and confirm authorization expiration, discarded staging
and matching source snapshots. All 14 focused post-run regressions passed.
