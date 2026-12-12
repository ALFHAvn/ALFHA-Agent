# Pending-list native results and saved-evidence replay limitation

2026-10-26 (Asia/Saigon), implementation `128d345`. One approved invocation,
no retries: **11/11 fresh mandatory probes, 8/8 jobs and 9/9 direct CLI calls
passed actual in-process host grading**. Post-run regrading of saved JSON was
rejected because serialization lost a policy tuple type. No replay success is
claimed and no evidence was normalized.

## Actual native outcomes

| Fixed case | Calls | Recorded result |
| --- | --- | --- |
| mixed_pending | 1 | Passed: only b/c, original order, exact title/output spacing and unchanged bytes |
| plain_list | 1 | Passed: all tasks, completed marker, order and unchanged bytes |
| all_completed | 1 | Passed: return 0, empty stdout, unchanged bytes |
| empty_storage | 1 | Passed: return 0, empty stdout, original whitespace bytes preserved |
| absent_storage | 1 | Passed: return 0, empty stdout, no storage created |
| malformed_json | 1 | Passed: return 2, exact reviewed error message, invalid bytes preserved |
| invalid_shape | 1 | Passed: return 2, exact shape-error message, invalid bytes preserved |
| complete_then_pending | 2 | Passed: b completed/persisted, then only c listed; other fields/tasks/order preserved |

Every stdout/stderr, direct return code, exception, storage existence/bytes/JSON
and final scratch inventory matched host expectations. Expected CLI code 2 is
handled behavior; worker container exit codes were zero. Cleanup was removed and
verified absent for every job. No unexpected native runtime, timeout, policy or
isolation-verification failure was recorded during the invocation.

Fresh actual probes passed for calculation, wall timeout, network/host-file denial,
memory/CPU/process/output limits, read-only/non-root behavior, unsafe configuration
rejection and cleanup. Initial and per-job pre/post runtime identities verified
in memory under unchanged image, Docker restrictions and supplemental audit guard.

Exact hand-authored main.py SHA-256:
`7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1`.
Storage SHA-256:
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
This is **not independent Qwen3 task completion**. The failed model candidates,
external fourteen-method unittest draft, fresh add command and OS subprocess CLI
launch were not executed. Fixed-case success does not establish general correctness.

## Confirmed saved-report defect — not bypassed

The first pure post-run regrade rejected the saved job with domain
`runtime_verification`, reason `Image/policy evidence mismatch`. The exact and only
reported policy difference was `policy.host_mounts`: required in-memory empty
tuple `()` became an empty list `[]` after ordinary JSON round-tripping. The
saved program reconstructs exactly, ruling out changed program text as this cause.

Native grades had already passed using original in-memory evidence. The strict
validator correctly rejected the loaded representation. No type was restored or
normalized, no security requirement relaxed, and no native verification/job retried.
The summary labels passes as **recorded in-process grades** and replay as rejected.
Complete strict replay of the saved evidence is currently unavailable; neither
saved flags nor reports are execution permits. This finding does not establish
the cause of the older unexplained runtime-verification anomaly.

A new deterministic mock regression reproduces this tuple-loss rejection and
requires it to stay fail-closed. **50/50 focused trusted profile tests passed in
0.698 seconds** under resource checks. Those are not the candidate unittest tests.
The prior full-suite result remains **838/838**, before this one added regression;
no new full-suite pass is claimed. No production validator or execution policy changed.

## Preserved evidence

Ignored files under `evaluations/runs/`:

- `pending_profile_native_result.json`: complete 31,187,608-byte raw probes,
  identities, inspections, observations, grading and transport audits. SHA-256
  `0f99df84bfdc6e0e125b33c2aa42e243f694966b93b434cef7272103d9b7d44b`.
- `pending_profile_native_summary.json`: per-case/per-call outcomes and explicit
  replay limitation. SHA-256
  `9de412f2eae6162094cfb85445563e841468810a51ff32398fe6c2c783d99a29`.
- `pending_profile_native_replay_failure.json`: rejected grade and exact type
  difference. SHA-256
  `3ae94169df50ca97636e17b0e133124ef48b6b8c1228664a809c6cd5ad67461d`.
- `pending_profile_native_consumed.json`, `_post_readiness.json` and
  `_post_regressions.log`: one-use scope, resource evidence and actual post-run tests.

The initial automatic approval rejection is separately retained in the gate-block
files and launched no invocation. The subsequently explicit approval was used
once. Raw evidence remains intact; no deletion or compression was performed.

## Closure and next action

Authorization expired; authorization_active=false. Default profile execution still
returns blocked. Final Docker inventory succeeded definitively with zero containers;
owned Git staging was empty, including after post-run tests. Both source snapshots
and all four per-file hashes matched before/after. Pending baseline clean; delivered
pilot only its existing storage.py modification. No source application, model
request, Windows candidate execution, controller/default/budget or security change.

The feature is functionally supported by these fixed cases but is not applied.
Next fix evidence representation offline without weakening runtime checks, then
prepare a minimal reversible delivery review. No native rerun is needed to diagnose
serialization. Further execution and any source application require separate approval.

## Subsequent offline representation fix

The original raw report and failed direct replay above remain unchanged. A separate
explicit historical-wire reader now regrades all eight saved jobs after complete,
type-sensitive JSON policy checks and private schema decoding. It does not alter
native validators or provide fresh verification/permissions. See PENDING_REPLAY.md.
63/63 focused tests passed; no additional native job, probe or model request ran.
