# Focused candidate Docker evaluation: stopped before candidate execution

One invocation under the user's approval of the frozen packet at `e6b33d2`.
**11/11 fresh mandatory isolation probes passed. No candidate job or CLI call ran.**
The invocation was not retried or resumed; authorization expired.

| Approved job | Planned calls | Observed functional result |
|---|---:|---|
| mixed_pending | 1 | Not executed |
| plain_list | 1 | Not executed |
| all_completed | 1 | Not executed |
| empty_storage | 1 | Not executed |
| absent_storage | 1 | Not executed |
| malformed_json | 1 | Not executed |
| invalid_shape | 1 | Not executed |
| complete_then_pending | 2 | Not executed |

All nine calls have no return/stdout/stderr/storage observation or pass/fail result.
This is neither 0/8 implementation success nor an implementation/policy rejection.
Functional correctness remains unknown. Source/job/profile/manifest/image checks
passed; the stopping domain was host resource readiness before mixed_pending.

## Exact stop and invocation-screen deviation

Initial available RAM was about 4.71 GiB. After the probes, the next resource check
reported **2.71 GiB available RAM**, **17.51 GiB commit headroom**, no competing
Python workload. The invocation applied the generation-class **4 GiB RAM / 10 GiB
commit** screen; the RAM requirement failed. No further candidate operation ran.
The decline occurred during the probe batch, but no allocation trace establishes
its consumer or a leak. It is not evidence that container limits failed: the actual
memory, CPU and other enforcement probes passed.

**The driver selected an unnecessarily stricter host screen than the established
reference Docker procedure.** `task_manager_pending_native_once.py` used the
existing regression-class **2 GiB RAM / 4 GiB commit** screen for controlled Docker
jobs. The new invocation instead used check_readiness('generation'). Neither the
resource module nor numeric thresholds changed, but the runner selection differed.
That difference contributed to this abort; do not present it as a candidate defect.

The frozen packet specifies child-container restrictions, not a new numeric host
resource class. The stricter choice should have been surfaced in the pre-run review.
No retrospective reclassification of the failed check, switch of class, retry or
execution under the consumed approval was performed.

## Actual isolation and final state

Fresh controlled probes passed: normal calculation, wall timeout, network denial,
host-file denial, memory limit, CPU limit, process limit, read-only/non-root,
bounded output, unsafe configuration rejection and cleanup. Probe-run pre/post
image, runtime and strict policy evidence verified with the unchanged Docker backend.
This proves those observed probe outcomes, not candidate functional correctness.

Final mandatory inventory definitively reported no containers. Temporary Git
staging was empty. All four original project snapshots matched their starting
states. Default profile execute still returns blocked; no persistent enablement,
source application, live model request or Windows candidate execution occurred.

Post-run trusted regression readiness passed under its existing regression class.
**99/99 focused mock-based regressions passed**, without containers or candidate
execution. This separate test run is not a retry of the failed evaluation gate.
No full regression suite was run.

Full raw evidence is preserved in
`evaluations/runs/focused_pending_native_result.json`; per-job/per-call unexecuted
outcomes and the exact resource failure are in `focused_pending_native_summary.json`.
The consumed marker and `focused_pending_native_post_*` retain approval and test
evidence. Saved JSON was not regraded or normalized into live verification.
Full-report SHA256: `d1585084f51187cb4586daa331033ffc4a5c30f4acc713bfb0e0faf34ad468ad`.
Summary SHA256: `b878a39e691e12ff67d095ab988c7bd5376b37264baa4c723f3bfbebdd2154ac`.
The additional read-only final check after regressions also verified empty Docker
inventory/staging, unchanged sources and unchanged packet/profile identities;
see `focused_pending_native_final_integrity.json`.

## Comparison with the hand-authored reference

The reference previously passed 8/8 jobs and 9/9 calls under the same case data.
It was not rerun. The model candidate has **zero executed cases and nine unexecuted
calls**, so no functional quality comparison is available. Its earlier static pass
remains valid but insufficient. The candidate hashes and frozen packet are unchanged.

## Proposed correction for a separately approved invocation

Keep the packet, all eight exact programs, candidate hashes, eleven mandatory
fresh probes, strict runtime verification, Docker limits, cleanup and default-deny
binding unchanged. The proposed invocation-only correction is:

```diff
-value = check_readiness('generation')
+value = check_readiness('regression')
```

This restores the established controlled-Docker host screen; Qwen3 generation
retains its 4/10 requirement. It is less strict than this aborted invocation, so
it must be explicit in a **fresh approval**, not silently applied to the old one.
Use fresh single-use evidence paths and the reviewed current commit binding; never
overwrite or reuse the consumed marker. Only then may the same eight frozen jobs
run, once each, after eleven newly passed probes. No automatic retry is scheduled.

Alternatively, retain 4/10 for Docker and reduce ordinary workload enough to pass
after probes before requesting a fresh run. Do not change Windows settings, kill
unrelated processes, unload models, alter container controls or expand candidate
scope as a workaround. The next useful decision is host-screen review and a fresh
execution authorization, not another model-generation experiment or infrastructure.
