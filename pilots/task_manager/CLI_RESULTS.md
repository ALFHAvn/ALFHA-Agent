# Task Manager CLI: actual Docker results

On 2026-10-26 (Asia/Saigon), one approved invocation at `117d20c` completed all
five reviewed jobs. No retry, model request or source application occurred.

| Fixed job | Direct main(argv) calls | Outcome |
| --- | ---: | --- |
| complete_and_list | 2 | Passed |
| repeated_completion | 3 | Passed |
| missing_id | 1 | Passed |
| absent_storage | 1 | Passed |
| invalid_storage_shape | 1 | Passed |

**5/5 jobs and all 8 calls passed host-side grading.** Completion/repetition
returned 0 and printed the expected messages/listing; persisted JSON preserved
unrelated tasks, order and unknown fields. Missing/absent storage returned 1 with
the expected message and unchanged bytes or absence. Invalid shape returned 2
with the expected error and unchanged bytes. CLI return codes are distinct from
the successful observation-driver exit. Each call's actual stdout/stderr and
storage state were independently graded, not inferred from a completion message.

## Security and closure

All **11 fresh mandatory probes passed before candidate execution**: normal
calculation, wall timeout, network denial, host-file denial, memory, CPU, process,
read-only/non-root, output bounds, unsafe configuration rejection and cleanup.
Every job had successful pre/post verification, unchanged runtime identity and
verified container removal. No runtime error, policy rejection, malformed result,
cleanup failure or isolation anomaly was recorded. The reviewed stdlib/argparse/
audit paths worked under unchanged restrictions for these fixed cases. This is
not evidence of an arbitrary-Python sandbox or all possible audit-hook bypasses.

Authorization expired, default execute stays blocked, and fresh post-regression
Docker inventory was definitively empty. Temporary Git staging was empty. All
four source hashes matched pre-run values; pilot HEAD remains
`a1453bb25c4029892d9eae7a5b6832f79afc8838` with only its previously approved
storage.py modification. No tests, CLI, README or source file changed in this run.

## Exact evidence

- Storage SHA256: `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
- Main SHA256: `1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c`.
- CLI profile SHA256: `522d0e5e14d4ec3a6d8c0c6dd8c96ab95bb02f80c3f9dad01192736f29262fa9`.
- Raw result SHA256: `8999eef27c35d349374f50f29f3896bb2d2afb70c52d54fc5fe60de362beb671`.

`evaluations/runs/task_manager_cli_functional_result.json` retains raw probe,
transport, inspection, per-call grading, identity and cleanup evidence.
`task_manager_cli_functional_summary.json` includes actual return codes/output,
source hashes and fresh final inventory. The consumed marker is
`task_manager_cli_execution_consumed.json`; it cannot authorize another run.
The sealed execution review remains unchanged. These reports are locally retained
and ignored by Git.

Post-run trusted/mock regressions passed **65/65** under resource/workload checks:
`evaluations/runs/cli_post_execution_regressions.log` and readiness JSON. No
candidate or probe jobs were repeated by those tests. The previous full offline
suite passed 805/805; it was not repeated for this unchanged-code invocation.

## Completion boundary

This is the delivered **hand-authored fallback**, not independent Qwen3 task
completion. Its nine earlier storage cases and these CLI jobs provide real fixed-
case evidence for persistence and CLI logic. The drafted twelve unittest methods
remain undelivered/unexecuted. Direct main(argv) does not cover OS-level launch,
packaging or installation. No general software engineering competence is claimed.

Stop expanding Task Manager benchmarks/policy merely to accumulate checks. Return
to practical independent implementation and everyday review usability, preserving
the failed model candidates as offline examples. New generation, execution, source
application or policy changes still need separate scope and authorization.
