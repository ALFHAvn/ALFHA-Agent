# Exact Coder storage binding — offline implementation complete

Subsequent separately approved execution completed: 9/9 jobs, 11/11 calls and
11/11 fresh probes passed. Approval expired; native execute remains blocked.
See CODER_FUNCTIONAL_RESULTS.md for actual evidence and limitations.

Implemented after separate offline-only approval of CODER_VALIDATION_REVIEW.md
at 1675e01. No candidate execution, probes, generation or source application ran.

## Boundary

New module: evaluations/task_manager_coder_storage_profile.py.
Profile: reviewed-task-manager-coder-storage-v1.
Only source accepted: storage.py SHA256
`611d8064916f4e8e04bacfb62870cdd49709ec8c7a176f84a380233409216799`.
Extra/missing filenames, different bytes, arbitrary jobs and modified inputs fail
closed. main.py, generated tests, README and all other sources are excluded.
The native execute function always returns blocked; job data and saved reports
cannot enable it. No persistent execution grant or general trusted-source registry.

The original hand-authored profile and worker remain unchanged. The new binding
pins the original provider, base worker and acceptance manifest. The worker text
changes exactly the profile identifier and approved storage hash, with exact-count
checks; it is never imported or run on the host. Program/job hashes bind actual
source, fixture, request ID, fixed case and image. Only input fixture/IDs enter
the container request; expected outcomes remain in host grading.

Host grading rules are a static copy of the original strict storage grader,
resolving validate_job to the new exact binding. An AST-equivalence test compares
both grading functions, and the old provider source is pinned. This avoids
runtime global patching or changing historical profile identity. Future grader
changes require deliberate review and synchronized tests; drift blocks job setup.

Retained controls: pinned image, non-root, read-only root, network none, no host
mounts, dropped capabilities, no-new-privileges/seccomp, CPU/memory/PID/time/output
limits. Existing supplemental audit confines supported file operations to the
per-job container scratch root. It is not a general Python security boundary;
hash identity and mock grades do not establish native isolation or behavior.

## Actual verification

**88/88 focused trusted tests passed** in the final run under unchanged regression
resource readiness. This is not a full-suite result. Includes nine new binding
tests and existing storage, focused pending, CLI, execution-backend and Docker
transport regressions. All observations are synthetic; no candidate invocation.

Checks cover exact-source acceptance; missing/extra/changed source and hashes;
immutable identity map; case/worker drift; identical grading rules; malformed
jobs/programs/authorizations; forged, duplicate, extra and missing observations;
incorrect persisted state; runtime errors; timeout/output/cleanup/inspection
failures; missing isolation evidence; filesystem/process denial; default blocking.
All five original protected source snapshots match; temporary staging is empty.
Old candidate outputs, task fixtures, expected answers and default model unchanged.

Ignored evidence: evaluations/runs/persistence_coder_binding_tests.log,
persistence_coder_binding_test_status.json and persistence_coder_binding_readiness.json.

## Proposed execution scope — separate approval required

Frozen packet: evaluations/runs/persistence_coder_execution_review.json.
Packet SHA256:
`062edb2d977f8a93333ecc17cdba77b6665b1c51a54bea9fc758c63c52b6b57e`.
Profile SHA256:
`94c5b90a2239823637c39739f2f00c17668c1a24719d098baeec200c76b93339`.

Exactly nine Docker-only jobs, eleven complete_task calls: complete, repeated
(three calls), already_complete, missing, case_sensitive, empty, absent,
invalid_json and invalid_shape. Identical original storage acceptance. No retries,
CLI/tests, source edits, policy expansion or additional generated code.

Before execution, require fresh Docker 2 GiB RAM/4 GiB commit readiness, pinned
image/candidate/program/manifest identities and all eleven mandatory fresh probes.
Native transport owns workload exclusion; do not nest an outer lock around it.
Before/after runtime verification and independent grading must succeed. Stop on
mandatory failure, preserve raw evidence, expire authorization on every exit,
verify container inventory/staging empty and originals unchanged. No prior probe
result authorizes this packet. Execution remains unapproved and disabled now.

Existing review caveat persists: candidate catches save-helper ValueError; fixed
cases do not inject save errors, crashes or concurrent writes. A future pass
establishes only the fixed behaviors, not general coding reliability or deployment
readiness. Source application always requires a separate reviewed approval.
