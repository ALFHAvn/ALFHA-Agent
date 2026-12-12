# Pending-list feature delivered: main.py only

2026-10-26 (Asia/Saigon). The user approved the exact controlled application in
PENDING_APPLICATION_REVIEW.md at `12b3062`, including guarded restoration if needed.
The single application succeeded without retry. **Rollback was not required.**

## Final source state

Only `[local path redacted]` changed.
Its SHA-256 is the reviewed, Docker-tested candidate:
`7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1`.
It adds list --pending and skips completed tasks while retaining existing parser
setup, formatting, command branches, error handling, imports and module guard.

All other source bytes, ACLs and file attributes stayed unchanged. main.py's exact
original SDDL/owner and Archive attribute were preserved. No ACL was changed or
permission widened. Final source inventory remains .git and the four source files;
no task data, tests or delivery temporary files were added.

| Repository | Final Git state |
| --- | --- |
| workspace/task-manager-pending-pilot | Intentional uncommitted `M main.py`; HEAD unchanged at c86a3d23af9c57a56f29ab50016380524f3ea7aa |
| workspace/task-manager-pilot | Unchanged prior `M storage.py`; no pending-list application here |

No source commit, branch switch, reset, clean or history change occurred. The
ALFHA development repository contains only this documentation/roadmap milestone.

## Actual application checks

Fresh resource, reparse/hardlink, source hash, starting commit/cleanliness, inventory,
permission and process checks passed. No Python/agent/test process was observed.
Read handles excluded writers while preparing the replacement. The fresh exact-byte
backup was flushed, read back and matched both prepared original bytes and the
starting Git blob's hash:
`1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c`.

The owned sibling's bytes, inherited ACL and attributes matched before replacement.
The hash-verified corrected helper received a nonempty absolute backup path and
used same-directory File.Move; no null backup/File.Replace or copy fallback.
Immediate checks and an independent post-application closure confirmed destination
hash, all four ACLs/attributes and the single-file diff. There was no application,
rollback or cleanup error. Application authorization expired on completion.

Quiescence and immediate checks reduce conflicts but do not claim protection from
a hostile writer after Windows handles are released. This remains supervised
one-off delivery, not an automatic or general-purpose source-application API.

## Evidence and test scope

Preserved ignored record:
`evaluations/runs/pending_application_preparation/delivery-approved-20261026/`.

- `claimed.json`: one-use application scope.
- `main.original.bin`: verified exact-byte rollback backup, retained.
- `result.json`: replacement/permissions/expiration/no-rollback evidence, SHA-256
  `a63a42e15e45f20cc7d6b7ee1237c7300e1471446b724a647a2b49484154e512`.
- `closure.json` and `delivered.diff`: independent final integrity and exact diff.

The preparation packet, candidate data and prior native/historical results remain
unchanged. Source temporary siblings are absent; owned Git staging inventory empty.
Backups and records are evidence intentionally retained, not leaked staging.

No candidate code, CLI, unittest, regression suite, Docker job or model request ran
under this application approval. The delivered bytes are exactly those previously
passing eight Docker cases/nine direct CLI calls after eleven fresh probes; see
PENDING_NATIVE_RESULTS.md and PENDING_REPLAY.md. The most recent 63/63 focused
regression result predates this data-only delivery and was not rerun here.
The independent fourteen-method unittest draft remains uninstalled/unexecuted;
fresh Windows CLI launch/packaging and exhaustive behavior remain unverified.

## What this achieves and what remains

The disposable pending-list project now contains the functionally checked
hand-authored feature alongside its existing delivered storage implementation.
This is useful assisted delivery, **not independent Qwen3 task completion**.
The model's two failed candidates remain untouched and unapplied.

No execution/source-application grant remains active. Any future rollback or code
execution needs a new explicit approval and fresh state checks; the retained backup
is not authority to overwrite later edits. Default execution and automatic source
application remain disabled. Next return to model coding reliability using offline
analysis of incomplete function replacements, not further unapproved live trials.
