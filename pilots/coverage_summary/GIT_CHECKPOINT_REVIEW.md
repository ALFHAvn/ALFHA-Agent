# Time-window coverage Git checkpoint review

The delivered `coverage_windows.py` is the only unstaged change in the
disposable `workspace/coverage-summary-pilot` repository. Its SHA-256 is
`c63a38b017254bba50cc5308b84dc9b5933ea0f44c0f200ecf7f21d7108deb0c`, the
same bytes that passed all eight fixed Docker cases. The staged diff is empty.
File permissions, Git metadata and all eight protected pilot snapshots matched
the reviewed state. Temporary staging was empty. See the [delivery record](APPLICATION_REVIEW.md#approved-application-completed).

## Proposed one-commit scope

- Start from `main` at `7d0817db4004b8533526f26c9ecba6b3d8daeb15`.
- Create the new local branch `codex/coverage-summary-delivered` at that commit.
- Stage only `coverage_windows.py` and create one normal commit with message
  `Record Docker-verified time-window coverage` using the existing Git identity.
- Preserve the original `main` ref, source bytes, Windows permissions and all
  other project files. The approval is for a local checkpoint only.

The [checkpoint packet](../../evaluations/runs/coverage_summary_live/application/git_checkpoint_preparation.json)
has SHA-256 `14dd1a128842928b914b90628263f2d32d4cbbaf42eb87843ccf7cf7b02237e3`.
It pins the delivery evidence, file hash and metadata, refs, index, source
snapshots and configured identity. Its authorization flag is false.

## Verification procedure

1. Reverify the packet and evidence hashes, worktree and staged state, exact
   branch and HEAD, destination bytes and metadata, protected snapshots and
   branch availability. Check for links, filters, attributes and active Git
   operations.
2. Follow the [prior one-attempt checkpoint procedure](../restock/GIT_CHECKPOINT_REVIEW.md#prepared-one-attempt-procedure)
   using the coverage scope and commit message above. After staging, verify
   the blob hash and the single changed path before committing.
3. Verify the new commit's sole parent, changed path and committed bytes,
   then confirm a clean pilot worktree and the original `main` ref. Preserve
   the result and expire authority. On a failed check, stop and preserve the
   observed state for review.

Preparation inspected source and evidence only. The eight functional cases,
11 isolation probes and 96 focused regressions are from the validation stage.

## Approved checkpoint completed

The pilot created one commit, `5b28794c77be37962c2b76807018bbab298b9778`,
on `codex/coverage-summary-delivered`. Its sole parent is `7d0817d`, and
its sole changed path is `coverage_windows.py`. The staged blob, committed
blob and worktree file all matched the reviewed candidate hash. The pilot
worktree and index are clean, and the original `main` ref still points to
`7d0817d`. File permissions and all eight protected snapshots matched.

Authorization expired after one local commit. The
[checkpoint result](../../evaluations/runs/coverage_summary_live/application/git_checkpoint_result.json)
has SHA-256 `924ca513142e99358e17044da58c17e2e22e15d0eeb1f0ad9f0a848471abeefe`.
