# Task Manager application: failed before source replacement

2026-10-25. User explicitly approved the exact storage-only delivery reviewed at
`9ba24a6`, including restoration of verified original bytes on failure.

## Actual outcome

The one-use application operator passed the original/candidate/fixture hashes,
source HEAD/cleanliness, directory inventory, ancestor/file reparse checks,
rollback readback and exact sibling ACL/attribute checks. No Python workload was
running; Ollama was serving only. Source handles excluded writers while preparing
the owned replacement file. No candidate program or tests executed.

The attempted replacement failed with:

`Exception calling "Replace" with "3" argument(s): "The path is empty. (Parameter 'path')"`

PowerShell converted the `$null` backup-path argument passed to `.NET File.Replace`
into an empty path. The operator should have verified this file-operation binding
on trusted fixtures before touching the pilot. This is an operator defect, not a
candidate functional failure or Docker/security failure.

The original storage hash remained
`37615cdf2b17e6c21329da2c1bd293493ab9fb563cbdce37e811049b618c263a`.
The failure handler reverified all originals and ACL/attributes; no restoration
write was necessary. The owned temporary candidate was removed after its type and
hash were verified. Pilot Git status is clean, HEAD unchanged, and only the four
original files plus `.git` remain. No isolated staging was created. ALFHA's source
tree was clean before this status documentation. Application authorization is
consumed/expired; no automatic retry occurred. The completion feature remains
**not installed**. Test module and CLI remain unexecuted.

## Preserved evidence

Under `evaluations/runs/task_manager_application/` (ignored, not committed):

- `delivery-20261025/claimed.json`, `metadata.json`, `storage.original.bin`,
  `result.json`: original invocation, exact-byte backup and failure/closure.
- Result SHA256:
  `b6ddf2d32d0c196e3c815fc01f80108e2c01a0016a99aad150559b097f85526c`.
- Actual operator: `evaluations/runs/apply_task_manager_storage_once.ps1`, SHA256
  `c62babc48f6df8ef275ed297a11632522591b52812d2e6b07dab17351c7f7666`.

## Minimal correction, verified without executing candidate code

Trusted three-byte file fixtures confirmed that passing an explicit backup path
fixes the empty-path issue, but File.Replace then changed the SDDL automatic
inheritance control flag (`D:` to `D:AI`). Access entries stayed the same; the
existing exact-SDDL check correctly refused this metadata difference. The fixture
check stopped there; its files are retained in `replace-fixture-check/`.

A separate same-directory `.NET File.Move(replacement, destination, true)` fixture
check passed replacement byte checks, original-backup verification, restoration
byte checks and **exact SDDL equality**. It uses already verified sibling
permissions and the independent byte backup, without changing any ACL or security
policy. Evidence: `move-fixture-check/result.json`. These were trusted data-file
operations, not Task Manager unit tests, Docker jobs or candidate execution.

An inactive, non-runnable corrected operator draft is preserved as
`corrected_operator_review.txt`; it uses that same-directory replacement operation
for delivery/restoration. All original scope, pins, checks and single-use guards
remain. It is not a generic application API and is not enabled by this document.
As before, immediate checks cannot exclude a hostile external writer after handles
are released; delivery remains a supervised, quiescent-project operation.

Next decision: obtain fresh explicit approval for one corrected storage-only
application. Reverify all original evidence before it. Do not rerun Docker jobs,
model requests or tests merely to repeat already established functional evidence.
After delivery, focus on the local model's missing-persistence requirement failure.
