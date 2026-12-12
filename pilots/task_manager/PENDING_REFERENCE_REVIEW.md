# Hand-authored pending-list implementation draft

Prepared 2026-10-26. This is an assistant-hand-authored reference, **not Qwen3
output or independent ALFHA task completion**. No live request, candidate/test
execution or source application occurred. Functional correctness remains untested.

## Exact draft

`pending_reference_proposal.json` supplies one version 2 exact function replacement
through the existing isolated staging system. Its effective diff is only:

```diff
-    commands.add_parser('list')
+    list_parser = commands.add_parser('list')
+    list_parser.add_argument('--pending', action='store_true')
@@
             for task in load_tasks(args.file):
+                if args.pending and task['completed']:
+                    continue
                 marker = 'x' if task['completed'] else ' '
```

Candidate main.py SHA-256:
`7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1`.
Proposal SHA-256:
`ab3a0c6acb047cfe49487d3e6b46be60560a9ca822e7fa8b48bd77581c40c9f9`.

Only main.py changes, within the previously reviewed function. test_storage.py,
storage.py and README.md remain byte-identical. The module imports, function
signature and module guard are unchanged. The exact candidate source is retained
in `evaluations/runs/task_manager_pending_reference_corrected_staging.json`, with
the combined diff in `task_manager_pending_reference_corrected_diff.txt`.

## Static requirement review

| Requirement | Observed code; runtime status |
| --- | --- |
| Register list --pending | Subparser store_true flag, default False; not executed |
| Pending filtering/order | Skip completed tasks during the existing ordered iteration; not executed |
| Preserve exact format/titles | Existing marker/print statement unchanged; not executed |
| Plain list compatibility | False flag leaves existing loop output path; not executed |
| Empty/all-completed/absent lists | Existing load/loop/return structure retained; not executed |
| No storage rewriting | No write/save call added; existing storage loader unchanged; not executed |
| Preserve add/complete/error behavior | Existing branches, parser setup, parse_args and exception handler retained; not executed |

The independent acceptance draft remains SHA-256
`1972a75ea78fde7f745edba7405a457089c30109a0d4222d0c7d788eb3e9f625`:
six preserved baseline methods plus eight assistant-authored methods described in
`PENDING_IMPLEMENTATION_REVIEW.md`. None were executed or installed in a project.
The original failed model candidate remains unchanged and separately retained.

## Actual checks and preserved failure

The first hand-authored proposal incorrectly packaged two changes for main.py in
one batch. The existing validator rejected the duplicate filename as ambiguous,
staged nothing and discarded its workspace. That diagnostic is preserved in
`evaluations/runs/task_manager_pending_reference_staging.json`; validation of the
unchanged baseline in that report is not validation of the rejected draft. The
controller was not altered to accept it.

The corrected proposal uses one exact function replacement, charged **1/6**:

- Existing exact-match/atomic batch validation accepted it in disposable staging.
- Existing static validation passed; independent AST parsing and compilation
  without execution also passed.
- An independent AST comparison removed only the reviewed parser/filter additions
  from a copy of the candidate tree and matched the entire baseline module AST.
  This checks preservation, not runtime correctness.
- All three read-only file texts/hashes were unchanged. Both source snapshots
  matched before/after, and owned staging was discarded with inventory empty.
- **26/26 focused trusted planning/Python-review regressions passed** under resource
  readiness. They are not the pilot or draft acceptance tests. No full suite was
  repeated for data-only preparation.

Preserved ignored evidence uses prefix
`evaluations/runs/task_manager_pending_reference_corrected`: `_staging.json`,
`_review.json`, `_readiness.json`, `_diff.txt`, `_regressions.log`.
Staging report SHA-256:
`b3159ed4211e39fd5bda4429302c33841b1a2d6a652ce10c61265d345987c1ce`.
Authorship is explicitly hand-authored; model_requests=0.

## Remaining decision

This draft is ready for human inspection, **not delivery or execution**. The clean
pending-list baseline is unchanged; the delivered pilot retains only its prior
storage.py modification. There is no active model, execution or application grant.

Next prepare the smallest reviewed Docker-validation scope for this exact draft
using the existing backend. Current CLI profiles are exact-hash-bound to the old
CLI and fixed cases: they do not authorize this new source or unittest module.
Do not repin or broaden them silently. Any necessary profile change requires its
own review/approval, and running candidate code requires a separate explicit grant.
Prefer reusing direct main(argv) observations and independent host grading over
adding a new execution framework. No approval is inferred from this document.
