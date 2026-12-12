# Delivered completion enhancement: proposed Git checkpoint

## Completed under explicit one-use approval

The separately approved checkpoint succeeded on 2026-11-01:

- New/current branch: `codex/task-manager-completion-delivered`.
- Commit: `87b64afdfd0e85096603c99eaf77dc5846c0968c`.
- Sole parent: `ee87869a458822cfec2457dc124621633e79e948`.
- Only committed file: storage.py, two insertions.
- Committed and on-disk SHA-256:
  `5c6fa8835332283a9f74733de2d9096145a3c2f48dfe608d4fd4b6ffc4f75288`.
- Rename branch remains at the parent, and master remains at
  `7df9bf4c66c2c362f02085792c2739af177a0e0a`.
- Final pilot index/working tree: clean. Source bytes, ACL/owner/attributes,
  unrelated files, configuration and protected projects unchanged.

Fresh checks verified the exact reviewed snapshot and evidence, branch/HEAD,
empty staged index, absent new branch, safe paths and metadata, no attribute/filter
rules or index lock, and existing reviewed Git identity. Source read handles and
repeated ref/index checks guarded the procedure. One branch creation, one explicit
storage.py add and exactly one file-only commit invocation occurred. Hooks/signing,
helpers and newline conversion were suppressed per process, without Git config
writes. Parent, tree scope, exact staged/committed bytes, identity/message and
preservation of all prior refs were verified after commit.

No source bytes, other files or permissions changed; no push, repair, retry,
candidate execution, tests, model request or Docker operation occurred. Authority
expired and source read handles were released. The consumed marker, full command
log and result are retained under `evaluations/runs/complete_noop_git_checkpoint_*`;
the one-use launcher `checkpoint_complete_noop_once.py` must not be rerun.
Historical source snapshots remain historical and are not rewritten to fit the
new commit. New tasks need fresh snapshots and separate live/execution approval.

The proposal below is retained as audit scope, not continuing Git permission.

Read-only preparation preceded the separately approved checkpoint. The delivered
feature remains user-approved work.

## Exact transition for separate approval

- Repository: `[local path redacted]`.
- Starting branch: `codex/task-manager-rename-delivered`.
- Starting commit: `ee87869a458822cfec2457dc124621633e79e948`.
- Current change: only unstaged `M storage.py`, two inserted lines; staged index empty.
- Delivered/tested storage SHA-256:
  `5c6fa8835332283a9f74733de2d9096145a3c2f48dfe608d4fd4b6ffc4f75288`.
- Proposed new branch: `codex/task-manager-completion-delivered`, verified absent.
- Exactly one normal commit, sole parent the starting commit, message:
  `Record Docker-verified completion no-op behavior`.
- Existing reviewed author/committer: ALFHAvn / [email redacted], without
  configuration changes. Never use temporary@localhost from temporary Git helpers.
- Only storage.py may be staged/committed. No source bytes or permissions change.
- Preserve rename branch at ee87869 and master at
  `7df9bf4c66c2c362f02085792c2739af177a0e0a`; preserve every other existing ref.
- No push, amend, reset, clean, history rewriting, candidate execution or tests.

Review packet: `evaluations/runs/complete_noop_git_checkpoint_review.json`, SHA-256
`11e6da80ca10c6d934bb0178bec7e6332dfdb38baf2c1a0728b2bc4fd8b3f0e2`.
It pins source/refs/index/config/HEAD/files, metadata evidence, user identity and
functional/application evidence. It is data, not authorization.

## Reused one-attempt procedure

After separate approval, reverify all pins and exact repository/branch/commit,
ordinary paths and single hardlinks, ACL/owner/attributes, no conflicting files or
Git locks, empty staged index, absent destination branch, no attribute/filter rules,
and protected project snapshots. Abort on any missing evidence or mismatch.

Reuse the prior reviewed checkpoint approach: bounded argument-array Git calls,
sanitized inherited GIT_* overrides, per-process suppression of hooks, fsmonitor,
global/system helpers, newline conversion, filters and signing. Use the reviewed
existing user identity without changing configuration. Source read handles protect
bytes while repeated index/ref checks detect observed external changes; this does
not promise exclusion of arbitrary concurrent Git writers.

Create/switch once to the new branch from the unchanged starting commit. Stage
only storage.py; verify its staged blob matches the exact delivered bytes and
SHA-256, with all unrelated index entries/files unchanged. Commit once using the
fixed message and file-only scope. Verify sole parent, exact committed blob,
single-file diff, reviewed identity/message, clean working tree, original refs,
all source bytes/metadata, configuration and protected projects.

On any failure, stop without retry, resetting the index, branch deletion or
automatic repair. Preserve the actual branch/index/worktree state for review.
Expire authorization and retain complete command/output evidence. Historical
source snapshots stay immutable; future tasks require fresh source identities.
No generic source-commit API or persistent application permission is introduced.

## Actual preparation checks

The working-tree diff contains only storage.py; index is empty and proposed branch
absent. No unknown files, Git locks, repository attributes or local filters were
observed. File/path/link/hardlink and all three file-metadata checks passed against
delivery evidence. Existing rename/master refs and protected projects are intact.
Staging is empty. No code, model, Docker job or regression suite ran in this review.
Earlier 9/9 functional jobs, 10/10 calls, 11/11 probes and 58/58 post-run focused
checks remain evidence, not newly executed tests.

This checkpoint would make the same pilot usable for another authorized task
without copying it or bypassing dirty-file protection. Approval requested: one
new-branch checkpoint commit of the already delivered storage.py only.
