# Time-window coverage delivery review

The independently generated Qwen3 implementation is ready for a one-file
delivery to the disposable pilot. It replaces the stub with a complete
`summarize_coverage(intervals)` function. The exact bytes passed all eight
fixed functional cases after 11 fresh Docker isolation probes. The cases
cover exact duration, merged windows, preservation of inputs, and fresh
results. See the [functional result](REVIEW.md#approved-functional-result).

## Verified scope

- Destination is `[local path redacted]`.
- The pilot is clean on `main` at `7d0817db4004b8533526f26c9ecba6b3d8daeb15`.
- The current file, Git HEAD blob and [rollback copy](../../evaluations/runs/coverage_summary_live/application/coverage_windows.original.bin)
  have SHA-256 `2583f3c027de1f0dd324b1038cce2a198162e993d59d6550ed6e4a20a5425e80`.
- The [reviewed bytes](../../evaluations/runs/coverage_summary_live/application/coverage_windows.reviewed.bin)
  and Docker candidate have SHA-256 `c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c`.
  The [one-file diff](../../evaluations/runs/coverage_summary_live/application/coverage_windows.diff)
  shows the proposed replacement.
- The [preparation packet](../../evaluations/runs/coverage_summary_live/application/preparation.json)
  has SHA-256 `8c89036482752ac74d0770f89cd6f2e68c57947fade49e16a7969aabd57a6269`.
  It pins both byte copies, the diff, Windows owner, ACL and file attributes,
  and the existing guarded Windows replacement helper.

Preparation verified ordinary paths, a regular single-link destination, an
empty staging inventory and matching snapshots for the pilot and eight
protected projects. The backup and reviewed copy were read back outside the
pilot. The 96 focused checks are from the execution stage. Preparation only
inspected or copied bytes and checked metadata.

## One application after separate approval

1. Reverify the packet, result, helper and both byte hashes. Recheck the exact
   destination, Windows owner, ACL and attributes, pilot Git state, protected
   snapshots and any concurrent workload. Stop on a discrepancy.
2. Claim one attempt, create a fresh verified rollback copy outside the pilot,
   and prepare one exclusive replacement sibling containing the reviewed bytes.
   Require its Windows metadata to match the destination and check the
   destination again immediately before replacement.
3. Invoke the pinned helper with the explicit nonempty absolute backup path
   and original hash. Confirm the resulting hash and file permissions.
   Verify that only `coverage_windows.py` is modified in the unstaged pilot
   worktree and that Git state and protected snapshots match.
4. If the operation fails or verification is unexpected, restore the original
   from the verified backup only if necessary and safe. Stop if concurrent
   bytes are ambiguous. Verify temporary cleanup, expire the authority, and
   preserve the result.

The scope covers a single replacement and conditional rollback. A source
commit, generation and further execution require separate approval.
The rechecks detect observed conflicts. An external writer can still race
the final replacement.

## Approved application completed

The single replacement succeeded. The destination SHA-256 matches the
reviewed candidate above, and its Windows owner, ACL and attributes match the
original. The pilot remains on `main` at `7d0817d` with only
`coverage_windows.py` modified and unstaged. All eight protected pilot
snapshots matched. The original-byte backup was verified, and restoration
was unnecessary. Temporary replacement files and staging were absent at
closure, and the application authorization expired.

The [application record](../../evaluations/runs/coverage_summary_live/application/delivery-approved/result.json)
has SHA-256 `018c1129634b7448dcc201d4a5a77923fd16ecf4510d4ce2d8ff654cd17fd77d`.
The functional evidence remains the eight fixed Docker cases from the
validation stage.
