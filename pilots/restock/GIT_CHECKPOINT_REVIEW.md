# Delivered replenishment: proposed Git checkpoint

Read-only preparation, 2026-11-04. No branch creation, staging, commit, source edit,
code/tests/model/Docker execution or push occurred. Existing accepted work remains
unstaged and must not be reset, cleaned or overwritten.

## Exact transition for separate approval

- Repository: [local path redacted]
- Current branch main at120508399d7a704d0439ab1da9d876bd8d6ddf7c.
- Only unstaged `M restock.py`; staged index empty; no unknown files or locks.
- Exact tested and delivered source SHA256:
  `1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112`.
- Create absent branch `codex/restock-delivered` from that reviewed HEAD.
- Stage and create exactly ONE normal commit containing only restock.py.
- Commit message: `Record Docker-verified replenishment implementation`.
- Existing author/committer: ALFHAvn / [email redacted]. No configuration
  changes or temporary-checkpoint identity substitution.
- Preserve main at its original commit and every other existing ref/project.
  Preserve exact source bytes, Windows ACL/attributes, README and all other files.
- No source application, additional implementation, amend/history rewrite, push,
  code/tests or further Docker/model request is included.

Review packet: evaluations/runs/restock_git_checkpoint_review.json, SHA256
`1371e2f434301b0f759d059d1b12d5fe925917a44fe4923c6c500230cab0292a`.
It pins source/files/index/config/refs/HEAD, existing identity, metadata reader,
Windows metadata, protected snapshots and actual functional/delivery evidence.
Saved flags are false; this packet cannot grant or recreate authorization.

The implementation passed8/8 functional cases, including nested freshness/input
preservation, after11/11 fresh probes.86/86 post-execution focused regressions
passed. Those prior results are not rerun during checkpoint preparation. See
[functional evidence](FUNCTIONAL_RESULTS.md) and [delivery](APPLICATION_REVIEW.md).

## Prepared one-attempt procedure

Reuse the established checkpoint procedure used for the delivered pricing and
Task Manager changes; do not add a generic automatic source-commit API.

1. Freshly reverify packet/evidence/source identities, ordinary paths/single
   hardlinks, delivered owner/ACL/attributes, exact starting branch/HEAD/refs,
   sole expected dirty file, empty staged index, absent proposed branch and no
   concurrent locks, attributes, filters or unexpected files. Recheck protected
   projects. Any unavailable or conflicting evidence stops without repair.
2. Use bounded argument-array Git calls with inherited GIT_* overrides removed,
   hooks/fsmonitor/signing/external helpers/filters/newline conversion suppressed
   per process. Keep existing Git configuration untouched; use the reviewed user
   identity. Guard source bytes with read handles and repeat refs/index checks.
3. Create/switch exactly once to codex/restock-delivered from the reviewed commit;
   verify all old refs and source bytes/metadata/index remain unchanged.
4. Stage only restock.py. Verify its staged blob's exact SHA256 and one-file scope,
   preserving unrelated index entries. Create one file-only normal commit with
   the fixed message and identity. No retry on command/verification failure.
5. Verify sole parent, committed blob, one-file tree diff, identity/message, clean
   pilot status, unchanged main/other refs/config/source metadata/protected files.
   Preserve raw commands and state, release handles and expire authority.
6. On any failure, STOP without automatic reset, index repair, branch deletion,
   commit retry or push. Preserve actual inspectable state for review.

Read handles/checks detect observed conflicts; they do not guarantee exclusion
of every concurrent external Git writer. A successful checkpoint intentionally
changes only the new branch, HEAD/index and one new commit in this pilot. Original
source-frozen plans/old evidence remain immutable and stale; future coding tasks
need fresh reviewed source identities, not refreshed historical approval.

## Actual preparation evidence and requested approval

Delivered bytes match the tested candidate and application closure. Metadata
reader restock_checkpoint_metadata.ps1 observed only the two source files; its
hash/output are bound in the packet. Paths/link/hardlink/ACL/attributes checks,
no-attribute/filter/lock checks and all protected snapshots passed. Main remains
unchanged, proposed branch absent, root source state unchanged and staging empty.
Existing root Git identity read without modification. No new regression run is
claimed for this read-only Git/metadata review.

Approve exactly one checkpoint commit on codex/restock-delivered containing only
the already-delivered restock.py, preserving main and all source bytes. No push,
execution, new source changes or automatic repair is included.

## Completed under separate approval: 2026-11-04

Exactly one checkpoint commit succeeded with no repair or retry:

- New/current branch: codex/restock-delivered.
- Commit: a398be95f34147c5fe558345c3e7f1b17dbdb10b.
- Sole parent:120508399d7a704d0439ab1da9d876bd8d6ddf7c.
- Sole changed path:restock.py; committed bytes exactly match tested SHA256
  1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112.
- Original main remains120508399d7a704d0439ab1da9d876bd8d6ddf7c; all preexisting
  refs preserved. Source working tree/index are clean.
- Author/committer ALFHAvn / [email redacted]; fixed reviewed message.
  No Git configuration change, push, amend, source edit or execution.

Fresh checks verified exact reviewed state, identity, path/link/hardlink safety,
source/Windows metadata, staged blob, unrelated index entries, commit parent/tree,
original refs/config and protected projects. Read handles released, staging empty,
checkpoint authorization expired. No candidate/tests/model/Docker job ran; prior
8/8 functional vectors and86/86 focused checks remain the actual test evidence.

Raw commands and result retained in
`evaluations/runs/restock_git_checkpoint_result.json`, SHA256
`b063964e5a1f0f7dea8e995c3712ca6ff3a8a3698ed07318a115a52af7c20584`.
Fresh source snapshot and independent read-only closure:
`evaluations/runs/restock_git_checkpoint_closure.json`.
As-run one-use launcher: evaluations/runs/checkpoint_restock_once.py; DO NOT RERUN.

All old application/generation/review packets remain immutable and source-stale;
their approvals are consumed. Future work uses the new clean snapshot and freshly
reviewed requirements/permissions. This closes one supervised Qwen-generated feature
from request through independent functional validation, controlled delivery and Git
checkpoint. It does not establish general coding reliability. Return to useful
coding completeness on this baseline without more benchmarking of this feature.
