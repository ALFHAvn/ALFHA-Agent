# Completion enhancement: one-file delivery review

## Completed under separate one-use approval

The approved application on 2026-11-01 succeeded on the first attempt. Only
storage.py changed to the exact Docker-tested SHA-256
`5c6fa8835332283a9f74733de2d9096145a3c2f48dfe608d4fd4b6ffc4f75288`.
The feature is now delivered: completing an already-completed task returns success
without rewriting JSON, while the previously tested pending persistence path remains.

Immediately before replacement the procedure reverified root commit/clean state,
source branch/HEAD/refs/index/config/inventory, original/candidate/preparation and
functional-evidence hashes, helper identity, ordinary paths/ancestors/single hardlinks,
file metadata and protected projects. No Python/agent/test process was observed.
Read handles, repeated source/metadata checks and an immediate final check were
used; these are conflict detection, not a guarantee against arbitrary external writers.
The replacement helper received a valid nonempty absolute backup path with verified
original bytes. No alternate method or retry was used.

Destination hash, ACL/attributes, all other files, Git metadata/history and protected
project snapshots passed verification. No restoration was necessary. Delivery and
rollback temporary siblings are absent; staging is empty. Application authorization
expired. No code/tests, model or Docker jobs ran during delivery, and no security
policy or default model changed. The earlier 9/9 jobs, 10/10 calls and 58/58 focused
regressions remain the actual test evidence; no new test run is claimed here.

Pilot branch remains `codex/task-manager-rename-delivered` at
`ee87869a458822cfec2457dc124621633e79e948`, with precisely the intended uncommitted
`M storage.py`. This delivered change is user-approved work: do not reset, clean,
overwrite or automatically commit it. Old source-frozen generation plans are stale
by design. A future source checkpoint requires separate review/approval.

Application and rollback evidence are retained under
`evaluations/runs/complete_noop_application/delivery-approved-20261101/`, including
the verified original-byte backup, claim, exact delivered diff, result and closure.
Result SHA-256:
`a89981c66687c18d1b71f440e63d3a563302c880811b791e36ead9988f53c969`.
The one-use launcher `evaluations/runs/apply_complete_noop_once.ps1` and read-only
integrity verifier are preserved; the application launcher must not be rerun.

This closes one supervised Qwen3-generated small enhancement using existing trusted
surrounding code. It does not establish general coding reliability. The original
proposal below is retained for audit; its application approval has been consumed.

Prepared offline on 2026-11-01 before the separately approved application.

## Exact scope

Destination only:
`[local path redacted]`.

Current branch `codex/task-manager-rename-delivered`, clean commit
`ee87869a458822cfec2457dc124621633e79e948`.

- Original SHA-256: `d5494c37c12d85b906b02d178758586097059ae24bf429a0800640d191fbfb5e`.
- Tested candidate SHA-256: `5c6fa8835332283a9f74733de2d9096145a3c2f48dfe608d4fd4b6ffc4f75288`.

The complete diff is two added lines in the existing matching-record block:

```diff
         if task['id'] == task_id:
+            if task['completed']:
+                return True
             task['completed'] = True
             save_tasks(path, tasks)
             return True
```

The Qwen3-generated guard passed nine actual Docker jobs / ten calls after eleven
fresh isolation probes. Tests covered byte-preserving completion no-op, normal
persistence, metadata/order preservation, missing/empty states, rename regression,
original save-error propagation and zero-save behavior. Surrounding implementation
and CLI are previously trusted code, not newly generated work. No test module was
authored or executed by the model. See [functional results](VALIDATION_BINDING_REVIEW.md).

Nothing else is included: main.py, README, tests, other projects, Git metadata or
history, security policies and model defaults remain untouched. Application will
not run the candidate, tests, model or Docker jobs. It will leave only the intended
uncommitted `M storage.py` in the existing branch; no Git checkpoint is authorized.

## Prepared reversible evidence

Preparation packet:
`evaluations/runs/complete_noop_application/preparation.json`, SHA-256
`969b5c1a714441975dcc68d97897f7ed747c3da5fb697c14e3fe110a746c4df0`.

Exclusively created `storage.original.bin` and `storage.reviewed.bin` in that
outside-pilot folder preserve the exact original and tested candidate bytes.
Both were read back and verified. The original also matches HEAD:storage.py.
`storage.diff` retains the exact diff; `permissions.json` pins owner, SDDL,
attributes and single-hardlink observations for storage.py, main.py and README.
Paths and ancestors, including .git and the preparation folder, showed no
symlink/junction/reparse escape. Source files are ordinary and not ReadOnly.
These observations are neither an effective-write test nor protection against
future concurrent modification. Reverify immediately before application.

The unchanged, previously used Windows replacement helper is
`evaluations/runs/task_manager_verified_replacement.ps1`, SHA-256
`f30bb925c43ef7979af2fd041294c0e982f7d27798044f8a15fc08fe4dfa04ea`.
It accepts a verified nonempty absolute backup path and uses same-directory
File.Move with replacement, avoiding the historical null File.Replace argument.
No reusable source-application API or fallback method is introduced.

## Proposed one-attempt application procedure

1. After separate user approval, reverify all packet/source/candidate/backup/helper
   and functional-report hashes, full source/protected snapshots, exact branch and
   clean Git state, allowed destination, path/link/hardlink checks and ACL/attributes.
   Observe conflicting agent/test/project activity; do not terminate processes or
   change permissions to force progress. Abort on conflicts or missing evidence.
2. Record one-use application consumption. Create and verify a fresh original-byte
   rollback backup outside the pilot at a valid nonempty absolute ordinary path.
   Prepare one exclusively created, ALFHA-owned sibling temporary containing only
   reviewed bytes, with the original destination ACL/attributes preserved.
3. Use read handles and immediate source/metadata rechecks to detect conflicting
   changes. Release any handle incompatible with replacement only for the guarded
   replacement step. Invoke only the pinned ReplaceWithVerifiedBackup helper with
   explicit replacement/destination/backup paths and verified original hash.
   No automatic retry, alternate copy method, reset, clean or checkout.
4. Verify exact destination hash and original ACL/attributes, unchanged main/README,
   all other files/protected snapshots and Git metadata/history. Require precisely
   `M storage.py`; preserve the application diff and raw observations. No code/tests
   run during verification. Remove only verified ALFHA-owned temporary siblings.
5. If replacement fails or results differ, restore original bytes/metadata only
   where necessary and safe using verified backup evidence. If an unexpected writer
   makes ownership ambiguous, stop and preserve evidence rather than overwrite it.
   Report restoration need/outcome; never automatically retry the application.

Checks/read handles cannot fully exclude arbitrary external writers. Fail closed
on detected conflicts; preserve backup/evidence, expire authority and report source
state and temporary cleanup after completion or abort. The rollback reference is
not permission to overwrite later user changes.

## Actual preparation checks

Candidate, native-generation and functional evidence hashes verified. Functional
authorization is expired, execution remains disabled. Original/protected source
snapshots still match, pilot is clean and staging is empty. Preparation wrote data
copies outside the pilot only. No source edits, Git history changes, candidate
execution, model requests, Docker contact or new tests occurred. The previous
58/58 post-execution focused tests are retained evidence, not a new run.

Approval requested: exactly one controlled application of these storage.py bytes,
including guarded restoration if needed. All other consequential actions remain
outside scope.
