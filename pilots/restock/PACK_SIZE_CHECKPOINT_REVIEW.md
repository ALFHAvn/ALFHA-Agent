# Restock pack-size Git checkpoint review

The exact tested and delivered `restock.py` is the only unstaged change in
`[local path redacted]`. Its SHA-256 is
`4100943f3bf1c28c02b185a472eb69e27cfaee0eee7ce7e579dfd9d0c4373cf8`.
Delivery preserved Windows owner, ACL and file attributes. Preparation checked
those properties, single-link regular files, source and Git snapshots, the
empty staged diff, the proposed branch's availability and all seven protected
pilot snapshots. Temporary staging was empty. The 14 functional cases, 11
isolation probes and 101 focused regressions are prior results.
See the [delivery record](PACK_SIZE_APPLICATION_REVIEW.md).

## Scope for separate approval

- Start from `codex/restock-delivered` at `a398be95f34147c5fe558345c3e7f1b17dbdb10b`.
- Create `codex/restock-pack-size-delivered` at that exact commit.
- Stage just `restock.py` and create one normal commit with message
  `Record Docker-verified restock pack sizing` using the existing Git identity.
- Preserve both existing branches, all source bytes and file permissions.
  This approval covers only the local checkpoint. A push, source application,
  model request, code execution or retry requires its own scope.

The [checkpoint packet](../../evaluations/runs/restock_pack_size_application/git_checkpoint_preparation.json)
has SHA-256 `70073319f5221a395ea22dec9f70713f3126850dc64edf0a64f5e921719efaf6`.
It binds the exact source state, refs, index, permissions, configured identity
and delivery evidence. Its authorization flag is false.

## Verification sequence

1. Reverify the packet, delivered hash, source paths, permissions, protected
   snapshots and starting Git state. Check for concurrent locks, attributes or
   filters and verify that the new branch is still absent.
2. Use the [prior bounded checkpoint procedure](GIT_CHECKPOINT_REVIEW.md#prepared-one-attempt-procedure)
   with the branch, source identities and message above. Create the local
   branch once. Check the staged blob hash and sole staged path before committing.
3. Verify the new commit's sole parent, changed path and exact blob SHA-256.
   Check for a clean pilot, confirm existing refs and source metadata match and
   preserve the result. Stop on a failed check and leave the observed state
   available for inspection.

## Approved checkpoint completed

On 2026-11-23, the pilot created one commit on
`codex/restock-pack-size-delivered` at
`4953f38a721abb26a490bf8e8e80c47a063f6418`. Its sole parent is the reviewed
starting commit and its sole changed path is `restock.py`. The staged file,
committed blob and delivered worktree file matched the candidate SHA-256 above.
The existing branches, file permissions and protected pilot snapshots matched
the reviewed state. The pilot worktree and index are clean.

The one-use authorization expired. The
[checkpoint result](../../evaluations/runs/restock_pack_size_application/git_checkpoint_result.json)
has SHA-256 `6ca110dc205797ad34b7d671879b8d06431a3e18eeafc3a499ad077813d8e530`.
The checkpoint was local, and test evidence remains the prior evaluation.
