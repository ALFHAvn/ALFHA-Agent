# Repository layout and incremental organization

This document records the read-only audit at commit 013d786 on 2026-10-27 and the
proposed migration. The documentation-only batch adds navigation; it does not move,
delete, compress, archive or untrack existing files. No Python package migration
has been approved. Paths below are relative to the repository root.

## Layout at audit time

```text
ALFHA-Agent/
  README.md                     current capabilities and usage entry points
  DEVELOPMENT_ROADMAP.md        current priorities and standing boundaries
  DEVELOPMENT_HISTORY.md       retained development history
  *.py                         flat runtime modules and trusted developer tools
  test_*.py                    root-level regression tests and a historical copy
  *.md                         workflow, design and historical documents
  docs/                        navigation and this layout proposal
  evaluations/                 controllers, Docker workers, policies and fixtures
    runs/                      ignored raw results, snapshots, packets and scripts
  pilots/                      tracked pilot specifications, fixtures and reviews
  workspace/                   ignored local projects and pilot Git repositories
  .venv/                       ignored working Python environment
  .git/                        repository history and metadata
```

The audited root had 90 Python files (60 test modules) and 32 Markdown files.
There were 314 tracked files, including 146 Python and 131 Markdown files.
These are historical baseline counts, not assertions about future checkouts.

The preferred whole-function command is documented in [coding review](usage/CODING_REVIEW.md).
The earlier interactive entry point and legacy main.py remain separate. Run module
commands from the repository root; their current import/path behavior has not
been changed by organization work.

## Storage measurement

Logical file lengths at the audit; parent/child rows overlap. No allocation scan,
compression experiment or cleanup was performed. Global Ollama models, Docker
virtual disks and external temporary report storage are outside this total.

| Category | MiB | Meaning |
| --- | ---: | --- |
| Entire project | 637.18 | 668,135,452 bytes, 3,858 files |
| evaluations | 614.33 | Code, fixtures and evidence |
| evaluations/runs | 613.30 | Mostly raw JSON evidence; ignored |
| .venv | 17.46 | Working runtime; conditionally reproducible |
| .git | 3.50 | Essential repository metadata/history |
| pilots | 0.40 | Specifications, fixtures and reviews |
| workspace | 0.23 | Local source/pilot state; preserve |
| All tracked working files | 2.68 | 314 files; overlaps directories above |
| All ignored files | 631.01 | 2,238 files; not disposable by implication |
| Remaining bytecode | 0.014 | One source-backed cache file |

There were no ordinary untracked files, traversal/read errors, skipped reparse
paths or active alfha-git staging directories. Git reported 3.37 MiB of loose
objects, no packs and no garbage. Root cache directories may exist even when empty.

Largest ignored reports under evaluations/runs:

| File | MiB |
| --- | ---: |
| worker_integration_20261020T183113077401Z.json | 81.60 |
| worker_integration_20261020T182612272721Z.json | 81.59 |
| search_assisted_docker_result.json | 78.82 |
| step40_reference_integration.json | 62.96 |
| functional_live_20261020T171451704939Z.json | 36.07 |
| persistence_coder_docker_result.json | 34.17 |

The first two have different SHA256 identities; similar names/sizes do not prove
redundancy. Reports contain repeated inspection/audit evidence. Do not rewrite
historical reports to deduplicate it. Organization alone saves approximately zero
disk space and no meaningful Git space; this documentation adds a small amount.
No archive compression ratio or recoverable evidence-storage saving was measured.

## Current layout and remaining migration proposals

```text
ALFHA-Agent/
  README.md
  DEVELOPMENT_ROADMAP.md
  main.py                     retained compatible legacy entry point
  regression_check.py         retained compatible developer entry point
  alfha/                      internal modules, initially flat
  tests/                      active tests and shared test helpers
  docs/
    README.md
    REPOSITORY_LAYOUT.md
    usage/
    architecture/
    history/
      DEVELOPMENT_HISTORY.md
    pilots/
  evaluations/                initially retain exact paths
    runs/                     retain ignored evidence in place
  pilots/                     preserve fixtures and review records
  workspace/                  preserve local project state
  .venv/
```

Incremental move map, subject to separate review:

| Existing files | Proposed destination |
| --- | --- |
| coding_*.py, interactive_review.py, proposal_protocol.py | alfha/ with command compatibility |
| region_*.py, selected_regions.py, review_*.py | alfha/, without introducing many subpackages |
| git_checkpoints.py, multi_file_tasks.py, resource_readiness.py | alfha/ after import/path audit |
| Active root test_*.py modules | tests/, with explicit discovery and shared-helper fixes |
| main_before_evaluation.py, test_agent_before_evaluation.py | Retain initially; later review historical-snapshot treatment |
| Current workflow guides for coding plans, scoped reviews, and review decisions | Moved to [docs/usage/](usage/) |
| Coding workflow, Git staging, selected regions, and approval designs | Moved to [docs/architecture/](architecture/) |
| Development history and seven historical write-ups | Moved to docs/history/ (local archive) |
| Task Manager pilot, review pilot, and scope example | Moved to [docs/pilots/](pilots/) |

Keep preparation utilities/prototypes in place until their actual role is reviewed;
do not package historical/prototype code merely because it is Python. Keep the
root README and developer entry points clear. Update inbound and relative links
with any later document move; do not rewrite historical claims or approvals.

## Risks and sequence

The first Python package batch moved `coding_protocol`, `region_coordinator`,
`region_handoff`, `region_response`, and `review_findings` into `alfha/`.
The next batch moved `review_acceptance`, `review_checklist`, and
`review_generation` into the same package.
The Python static review helper now lives in `alfha/review_python.py`. The
disconnected storage syntax prototype lives in `alfha/prototypes/`.
Public command entry points remain at the root, including `coding_plan.py`.

The documentation history batch relocated eight write-ups to `docs/history/`
and updated their navigation links. The root roadmap still links to the
archived roadmap snapshot (local archive).

Three test organization batches moved 67 active test modules into `tests/`.
The root retains the agent's approved test target (`test_agent.py`), the
historical copy, and the in-progress `test_region_generation.py` with its
shared fixture module (`test_region_review.py`).
Use the same `python -B -m regression_check`
command for the full suite. For an individual relocated module, use its
package name, for example `python -B -m unittest tests.test_multiline_protocol`.
The runner retains an explicit inventory covering both locations.

Subsequent runner correction: the seven current omissions below were added, plus
a small inventory test. All 60 active modules were run: 962/962 tests passed.
The historical copy remains excluded; future root-test omissions or duplicate
list entries now fail an inventory check. This does not change package paths or
collect ignored scripts/candidates. The baseline audit findings below are retained.

1. **Navigation first:** this three-file documentation batch. No source moves.
2. **Test-runner completeness:** audit the explicit regression list, then make a
   separate focused change. At baseline regression_check.py lists 52 of 60 root
   test modules. The omitted historical copy is test_agent_before_evaluation;
   current omissions are test_coding_review, test_focused_runs_plan,
   test_runs_profile, test_search_correction_plan,
   test_task_manager_coder_storage_profile, test_task_manager_search_plan and
   test_task_manager_search_profile. Distinguish deliberate exclusions from drift;
   do not import arbitrary ignored runner scripts or candidates via discovery.
3. **Small documentation moves:** later, with link checks and no fixture/policy edits.
4. **Package/test moves:** only after a separate risk review and compatibility plan.
   No repository-wide move as routine cleanup. Return to coding completeness work
   before undertaking a large structural refactor.

Python moves are high risk relative to navigation. Flat imports, mock patch paths
and cross-test imports must migrate together: 14 tracked files import helpers from
test_coding_workflow. git_checkpoints is imported by 56 tracked files. The explicit
test runner is not equivalent to recursive discovery; accidentally collecting the
historical copy would inflate coverage. Intentionally invalid syntax fixtures in
evaluations/cases must remain invalid and must not be mistaken for broken modules.

Location changes also affect __file__-derived paths. main.py anchors its workspace
to its own directory; pilot preparation locates fixtures relative to the module.
Some old evaluators insert the root into sys.path and load main explicitly. Keep
existing CLI commands usable rather than silently replacing them with new paths.

Docker profiles pin worker, policy and source bytes and locate adjacent files via
with_name/parents. Frozen jobs/manifests bind candidate identities and sources.
Even import-only changes can invalidate profile hashes. Do not edit old manifests
or reconstruct missing candidates to make a migration pass. Preserve old revision
and artifact identities; any new binding needs its own review and authorization.
Absolute local paths in historical plans/results must remain historical evidence,
not be mass-replaced with a new layout. Saved JSON is not runtime verification.

## Evidence retention

Retain unchanged raw model responses, exact candidate bytes/hashes, diffs, fixed
requests and expected results, runtime/isolation/cleanup evidence, interrupted and
failed runs, consumed-authorization records and referenced pilot state. Reports
for assisted work must retain that provenance; do not relabel repaired drafts as
independent model completion. Source-less or uncertain caches are not disposable.

Keep GitHub readable using tracked summaries and links to artifact identities.
The existing result documents serve this purpose. A future small human-maintained
evidence index could record paths, hashes, commits and provenance without adding a
new framework or publishing raw local paths/source indiscriminately.

Ignored evaluations/runs and workspace data are **not backed up by a Git push**.
Some review reports also live outside the project in Windows temporary storage.
Prefix/location alone is not deletion authority. Any later cold-evidence archive
needs separate approval, verified backup/restoration and unchanged restored hashes.
Active verification inputs must stay at required paths. Archiving or moving a copy
does not itself free disk space; no archive or deletion is approved by this plan.
Never let an evidence restore renew generation, execution or application authority.

## Dependencies and reproducible storage

The audit found Python 3.12.2 and thirteen installed distributions, including
pip. The [runtime and test dependency manifest](../requirements.txt) now pins
the twelve non-bootstrap distributions and their Windows x64 wheel hashes.
See the [setup instructions](../README.md#start-here) for creating a separate
environment and running an offline coding preview.

Current .gitignore excludes .venv/, __pycache__/, *.pyc, workspace/ and
evaluations/runs/. Retain these focused rules; do not hide source, Markdown or
all JSON to make the tree appear clean. Bytecode is regenerable only when source
and identity are confirmed; the measured remaining 14 KB is not a useful cleanup
priority. Do not run git clean, git gc, broad deletion or history rewriting for
this organization work.

No license, CI directory or .gitattributes was found at the audited revision.
License selection needs an owner decision. A future line-ending policy must
consider exact-byte hash bindings; do not normalize the repository wholesale.
