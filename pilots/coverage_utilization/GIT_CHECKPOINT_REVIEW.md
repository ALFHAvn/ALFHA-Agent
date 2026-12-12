# Utilization report Git checkpoint review

The disposable utilization pilot has exactly two unstaged changes,
`window_clip.py` and `window_metrics.py`. Both match the delivered bytes from
the job that passed eight original Docker cases and the precision check. The
index is empty. The read-only pipeline and merger, Windows permissions and
all ten protected project snapshots match the reviewed state. Temporary
staging is empty. See the [delivery record](APPLICATION_REVIEW.md#approved-application-completed).

## Scope for separate approval

- Start from `main` at `ee7e7b5b32a1dd9bb26f18f8e00a618fc05adb2f`.
- Create the local branch `codex/coverage-utilization-delivered` at that commit.
- Stage only `window_clip.py` and `window_metrics.py` and create one commit with
  message `Record Docker-verified utilization report` using the existing Git identity.
- Preserve the original `main` ref, the delivered bytes and Windows metadata.
  The approval covers a local checkpoint only.

The [checkpoint packet](../../evaluations/runs/coverage_utilization_correction_live/application/git_checkpoint_preparation.json)
has SHA-256 `1fdd2e500fbc81368f11f677580bd87d3eafda79152f2b3f2d1bab9137deef5d`.
It pins both file hashes, permissions, refs, index, source snapshots,
configured identity and delivery evidence. Its authorization flag is false.

## Verification procedure

1. Reverify packet and evidence hashes, exact branch and HEAD, empty staged
   diff, source bytes and metadata, protected snapshots and new branch
   availability. Check for links, filters, attributes and active Git operations.
2. Use the [prior bounded checkpoint procedure](../restock/GIT_CHECKPOINT_REVIEW.md#prepared-one-attempt-procedure)
   with this two-file scope. Before committing, verify that exactly two paths are
   staged and that each blob matches its SHA-256 in the packet.
3. Verify the sole parent, exact committed paths and both committed hashes.
   Confirm a clean pilot and verify that the original ref and source metadata
   still match. Preserve the result and expire authority. Stop on failure and
   preserve the observed state for review.

Preparation checked Git and filesystem evidence. The functional cases, isolation
probes and 99 focused regressions are from the validation stage.

## Approved checkpoint completed

One local commit, `93f3bb0f00814e26b50eca352f86ba37d4b050bc`, was created on
`codex/coverage-utilization-delivered` with sole parent `ee7e7b5`. It contains
only `window_clip.py` and `window_metrics.py`. The staged blobs, committed
blobs and worktree files matched both tested hashes. The pilot worktree and
index are clean, and the original `main` ref still points to `ee7e7b5`.
File permissions and all ten protected snapshots matched.

The authorization expired. The [checkpoint result](../../evaluations/runs/coverage_utilization_correction_live/application/git_checkpoint_result.json)
has SHA-256 `1d0d4f453589d1f7a082627239eb07a22d58d4ff333fc02c827da3d9d6797893`.
