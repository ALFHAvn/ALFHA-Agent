# Approved nine-job run aborted before candidate execution

On 2026-10-25 the user approved exactly nine Docker-only jobs at `240ec43`, subject
to all 11 fresh mandatory isolation probes. The invocation stopped on the first
mandatory probe failure. It was not retried or resumed.

## Actual outcome

| Item | Result |
| --- | --- |
| Resource/source/hash checks | Passed |
| Docker readiness/final inventory and pinned-image metadata | Passed |
| normal_calculation probe | Failed before execution: workload_unavailable |
| Other mandatory probes | 10 not run |
| Candidate jobs | 0 executed; all nine unattempted |
| Functional pass/fail score | Unavailable; no functional observations |
| Container creation/start | None recorded |
| Final Docker inventory | Definitively verified empty |
| Authorization | Expired; no retry |
| Default profile execution | Still blocked |
| Original sources and fixtures | Snapshot/content hashes unchanged |

Unattempted cases: complete, repeated, already_complete, missing, case_sensitive,
empty, absent, invalid_json and invalid_shape. No candidate, generated tests, model
request or source application ran. This is an infrastructure/orchestration failure,
not evidence of a Task Manager functional defect or an actual isolation violation.
The remaining isolation properties were not verified by this invocation.

## Confirmed root cause

The assistant-authored one-use operator runner held workload_guard('regression')
around the probe/job loop. Native DockerTransport.run_controlled already acquires
workload_guard('docker') for every execution. The guard is deliberately
non-reentrant. The first probe therefore refused the nested lock before reaching
the Docker execution body. There is no evidence that another user's workload
caused this denial; the runner's own outer guard explains the recorded failure.

Original failure: IsolationError with category workload_unavailable, message
"Workload exclusion unavailable: An ALFHA workload is already active; serialize
generation, Docker and regressions". The outer verification subsequently reported
"Isolation not verified". Full nested evidence is retained; the generic outer
message was not substituted for the actual cause.

The attempted runner and original result remain untouched. Future operator
orchestration must keep readiness/source/identity checks, but not hold an outer
workload lock across a native Docker operation. The transport must continue to
own its existing lock. Competing workloads must still cause refusal; do not bypass
or make the guard reentrant to obtain a pass.

Correct pattern, for a future separately approved invocation only:

```text
check resource readiness and fixed plan/source identities
run mandatory probes through the existing backend (transport owns each lock)
require definitive empty evaluation-container inventory
for each approved fixed job, once:
    check readiness, source/profile hashes and current runtime identity
    execute through verified backend (transport owns the lock)
    verify identity/cleanup and independently grade
    stop on any mandatory or unexpected runtime failure
expire authorization and preserve all outcomes
```

This pattern is not an execution authorization. The current invocation's claim
marker remains consumed, including though no candidate jobs ran. A future attempt
requires fresh explicit approval and a fresh one-use operator invocation; no saved
report or unattempted-job list recreates the expired authorization.

## Offline verification and preserved evidence

A deterministic regression exercises DockerTransport's actual native guard branch
with its entire execution body mocked. It reproduces refusal under an outer lock,
proves that no body ran, then verifies the transport-owned lock pattern. No Docker
commands or candidates run in that test. Production profile, Docker transport,
resource guard, limits and security policies were not changed.

Evidence under `evaluations/runs/`:

- task_manager_profile_functional_result.json: complete abort, preflight/probe
  evidence, all unattempted cases, final inventory and expiry.
- task_manager_profile_functional_diagnosis.json: exact classification/cause and
  reference to the immutable result.
- task_manager_profile_execution_consumed.json: exclusive one-use claim.
- task_manager_profile_abort_regressions.log and readiness JSON: actual mocked
  regression results. These are not functional tests of the candidate.

Result SHA256: `f71ee48548b5d8d6cb3ee8abfd6d9d8fa904fc1f2585b965d161d156d48fd25f`.
No candidate score or isolation success is inferred from the aborted run.

Post-abort validation: 74/74 focused mocked profile/backend/transport regressions
passed in 0.637 seconds under the resource gate. Full suite was not rerun for
this test/documentation-only change. The earlier 766/766 result is historical.

An inactive corrected operator draft is retained as
`evaluations/runs/task_manager_profile_corrected_operator_review.txt`, with summary
JSON beside it. It was only parsed as AST, never executed. It removes the outer
guard call and preserves both readiness-check call sites. An unconditional error
at its start prevents execution. It still contains the old consumed invocation's
bindings for review, so it is not a fresh runner or authority. New approval must
precede a separately bound one-use invocation. The attempted runner/result remain
unchanged; no native probe or candidate was retried.
