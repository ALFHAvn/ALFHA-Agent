# Utilization report delivery review

The reviewed files are Qwen3's first clipping edit and its reviewer-guided
metrics correction. Together they passed all eight fixed Docker cases and the
separately scored precision case. The delivered coverage merger and the
report pipeline are read-only. See the [functional result](EXECUTION_REVIEW.md#approved-functional-result).

## Exact scope

The destination is the disposable
`[local path redacted]` repository,
clean on `main` at `ee7e7b5b32a1dd9bb26f18f8e00a618fc05adb2f`.

| File | Original SHA-256 | Tested candidate SHA-256 |
| --- | --- | --- |
| `window_clip.py` | `232c74bb1939ba25a635825a999a1fbd9fcc26e0afbc2209c4b1bd5df9f9a2b3` | `a169ead1a9a105550b36937ce7d0980e366a5656474b7ea4021a85fa59a999c4` |
| `window_metrics.py` | `14470dff29a2be03f4ebabeed9b04677fa162b0eba6dc87204b9aee6d1146027` | `548728cb3e6258c30f0ea418f1a252fb79205b73fbc62d77573821cd8064cbf0` |

The [preparation packet](../../evaluations/runs/coverage_utilization_correction_live/application/preparation.json)
has SHA-256 `1f8c9904915e724ed10083137fc35c849264ad00a923ce0b3c07707e3f9ec15f`.
It pins the [combined diff](../../evaluations/runs/coverage_utilization_correction_live/application/utilization.diff),
Windows file metadata, application order, helper, and Docker evidence.
Both original-byte backups match Git HEAD and both reviewed copies match
the exact bytes sent to Docker. All copies were read back outside the pilot.
The pilot and ten protected source snapshots matched. Temporary staging
was empty.

## One application after separate approval

1. Reverify the packet, helper and evidence hashes. Check both destinations,
   all four source files, Windows owner, ACL and attributes, regular
   single-link paths, the pilot Git state, protected snapshots and active
   workloads. Stop if any evidence is missing or conflicting.
2. Claim the one attempt. Create and verify fresh original-byte backups
   outside the pilot and both exclusive replacement siblings beside their
   destinations before replacing either file. Require the sibling metadata
   to match the corresponding destination.
3. Replace `window_clip.py` first and `window_metrics.py` second with the
   existing pinned Windows helper. Pass each file's explicit nonempty
   absolute backup path and original hash. Before each replacement,
   recheck the expected intermediate state and target bytes. Verify each
   result immediately and verify the full pilot after both replacements.
4. If an operation fails, stop forward delivery. Inspect both destinations
   and restore only verified candidate bytes to verified original bytes
   in reverse order, where paths, permissions and protected state still
   support safe restoration. Leave ambiguous bytes intact for review.
   Record any partial delivery or incomplete rollback.
5. Verify the final hashes, permissions, file scope and Git state. Remove
   only owned, verified temporary siblings, retain the backups and evidence,
   and expire the authorization.

The two Windows replacements happen sequentially. A crash or external
writer between them can leave an intermediate state for review.
Successful application leaves exactly the two reviewed files modified and
unstaged on the same `main` commit. A source checkpoint, code execution and
further model requests each require separate approval.

## Approved application completed

Both replacements succeeded in the reviewed order. Their verified SHA-256
values match the tested candidates above. Windows permissions and the
read-only merger and pipeline matched their original metadata and bytes.
The ten protected snapshots matched. The pilot remains on the reviewed
`main` commit with exactly the two delivered files modified and unstaged.

Rollback was unnecessary. Before delivery, a trusted fixture simulated a
failure on the second replacement and verified restoration of the first
file and cleanup. The actual backup copies and
[delivery result](../../evaluations/runs/coverage_utilization_correction_live/application/delivery-approved/result.json)
are retained outside the pilot. The result has SHA-256
`c88b79e899b7827a8140c5f7e8f0a78a2fadb436b59e4f7d7a7d9c119387ec5d`.
Temporary replacement files and staging were absent and authorization
expired. Functional evidence remains the prior Docker job.
