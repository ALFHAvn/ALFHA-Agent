# Pending-list delivery: exact main.py application review

2026-10-26. Prepared from ALFHA `e4e0453`. **Not applied.** This is a one-project
supervised delivery, not a generic automatic source-application feature. The
current approval was used to prepare this concrete review; application needs an
explicit decision on the scope below. No code execution is proposed.

## Exact destination and bytes

Destination repository: `[local path redacted]`.
Starting HEAD: `c86a3d23af9c57a56f29ab50016380524f3ea7aa`, currently clean.
Replace **only main.py** with the exact hand-authored candidate:

| Bytes | SHA-256 |
| --- | --- |
| Current main.py / rollback | 1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c |
| Reviewed main.py | 7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1 |

This binds the new flag to the list subparser and skips completed tasks only when
--pending is supplied. Existing formatting, parser setup, add/complete branches,
error handling, function signature, imports and module guard stay intact. The
complete diff is retained in `evaluations/runs/pending_application_preparation/main.diff`.

Keep storage.py, test_storage.py, README.md and every other path untouched. Their
hashes remain respectively
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`,
`40d89e899ef1c3565291d81e826ff80a902cf8e0690c49e879cf72728851f101`,
`a347ad7baa50b19980fc704c2b0168867e675156e122e3d17339c1aed43998e1`.
Do not apply to the separate `workspace/task-manager-pilot` project; it retains
its prior delivered storage-only modification and is outside this delivery scope.

## What was actually tested

This exact main/storage pair passed 11 fresh mandatory probes and eight Docker
jobs/nine direct CLI calls under the separately approved completed invocation.
Those cases cover pending filtering/order/output, plain list, all-completed,
empty/absent/invalid storage and completion followed by pending listing, including
bytes/state preservation. See PENDING_NATIVE_RESULTS.md. Its raw report remains
SHA-256 `0f99df84bfdc6e0e125b33c2aa42e243f694966b93b434cef7272103d9b7d44b`.

The saved JSON tuple-loss issue was addressed by an explicit historical reader,
which regraded all eight jobs without changing runtime validators or original
evidence. That is historical consistency, not new execution/fresh verification.
See PENDING_REPLAY.md. No test execution is included in delivery.

The independent fourteen-method acceptance draft remains uninstalled/unexecuted.
The source test file keeps its original six methods. Fresh add-command behavior,
unittest execution and OS process CLI launch are not established by the nine direct
calls. This feature was hand-authored, **not independently completed by Qwen3**.

## Fresh preparation and rollback readiness

`evaluations/runs/pending_application_preparation/` holds:

- `preparation.json`, SHA-256
  `b367dbdafcb7dd7e83ea196dd001eb1e1786d434fe22bc69cefc93b2221cb087`:
  source identity, scope, all four pins, permissions, tree inventory and prior evidence.
- `main.original.bin`: exact current source bytes, read back and matching both
  original SHA-256 and the starting Git blob independently.
- `main.reviewed.bin`: exact candidate bytes, read back and matching the approved
  candidate hash. This is data, not an executable file invocation.
- `permissions.json`, `readiness.json` and `main.diff`.

All ancestors and four files passed link/reparse checks; hardlinks were rejected
by the existing safe-file guard. Source inventory is exactly .git plus the four
expected files, all tracked Git mode 100644. main.py is a regular 1311-byte source
file, owner ALFHA\ALFHAvn, Archive attribute 32, not ReadOnly. Exact SDDL and
attributes are preserved in the packet. No ACL/security change or write test on
source was performed; effective replacement access must be checked fresh.
Both project snapshots/hashes were unchanged after preparation; Git staging empty.
No regression suite, candidate, tests, Docker jobs or model requests were run in
this data-only step. Prior 63/63 focused regression result is historical, not rerun.

## Proposed one-time procedure, approval required

1. Keep the pending-list project quiescent. Reverify source/root/file links and
   hardlinks, exact HEAD/clean Git state, inventory, all four hashes, attributes,
   ACLs, packet and backup/candidate hashes. Abort on conflict or unavailable evidence.
   Do not stop applications or broaden permissions to force success.
2. Create one exclusive owned delivery record outside the source and verify a
   fresh exact-byte backup, flushed to disk and read back. Use the prepared backup
   and starting Git blob as independent references, not substitutes for fresh checks.
3. Create one exclusive randomly named temporary sibling of main.py containing only
   approved candidate bytes; flush/read back. Require exact original ACL/attributes
   on the sibling without widening ACLs. If inheritance differs, abort rather than
   changing security. Recheck all sources and Git identity immediately before rename.
4. Reuse the corrected trusted `ReplaceWithVerifiedBackup` helper, SHA-256
   `f30bb925c43ef7979af2fd041294c0e982f7d27798044f8a15fc08fe4dfa04ea`,
   from `evaluations/runs/task_manager_verified_replacement.ps1`. Supply a valid
   nonempty absolute backup path and original hash. It uses same-directory
   `.NET File.Move(replacement, destination, true)` after backup verification;
   do not substitute File.Replace with a null/empty backup or a broad copy fallback.
   Prior trusted data fixtures verified replacement/restoration and exact ACLs;
   they are not new functional tests or guaranteed effective access at this target.
5. Verify target candidate hash and permissions, unchanged HEAD and all other
   file hashes/ACLs/attributes, and Git diff limited to main.py. Retain final diff,
   source state, success/failure and cleanup evidence. Leave an inspectable
   uncommitted main.py change; no source commit/branch/history operation.

The proposed approval also covers **guarded restoration on this attempt's failure**:
if replacement reached the known candidate state but verification failed, restore
only main.py from verified original bytes, using one owned rollback sibling and
the same metadata checks. If the original bytes are already present, no restore
write is needed. If bytes are unexpected or external changes/permissions make
restoration unsafe, stop and preserve evidence; never overwrite unknown user work.
No automatic application retry. Remove only individually verified owned temporary
siblings after success/failure; keep all backups and evidence.

Immediate checks cannot defeat an uncooperative concurrent writer after handles
are released for Windows rename. This remains supervised/quiescent delivery, not
a concurrency-safe general application controller. Do not claim a backup guarantees
power-loss durability or that preparation establishes future write permissions.

Approval would cover only this main.py byte transition, necessary owned temporary
siblings and the guarded restoration above. It would **not** authorize tests,
candidate execution, model requests, dependencies, task-data writes, test/README/
storage edits, source Git changes, security settings or automatic future application.
