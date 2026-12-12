# Proposed offline exact-candidate validation binding

## Approved Docker execution: completed

On 2026-11-01, the separately approved one-use batch completed **9/9 jobs and
10/10 calls**, without retries. All **11/11 fresh mandatory behavioral probes**
passed before candidate dispatch. The approved image, frozen packet, exact source
hashes, manifest/profile identities and Docker host resources were verified.

| Fixed case | Calls passed | Observed result |
| --- | --- | --- |
| Pending completion | 1/1 | Correct flag persisted; fields, metadata and order preserved |
| Already completed | 1/1 | Success with original noncanonical JSON bytes unchanged |
| Repeated completion | 2/2 | Both calls successful with correct stored state |
| Missing ID | 1/1 | Existing graceful failure; no storage changes |
| Missing file | 1/1 | Existing graceful failure; no file created |
| Empty storage | 1/1 | Existing graceful failure; original bytes unchanged |
| Rename regression | 1/1 | Previously delivered rename behavior preserved |
| Pending save failure | 1/1 | One correct full-list save attempt; original injected OSError propagated; disk unchanged |
| Completed save trap | 1/1 | Exactly True, zero save attempts, no exception; disk unchanged |

Independent before/after runtime and cleanup evidence passed for every job. There
were no recorded isolation mismatches, policy rejections, unexplained runtime
errors, timeouts or output-truncation failures. The expected injected OSError was
graded as required error-propagation evidence, not an infrastructure failure.
The final raw Docker inventory was saved before interpretation and verified empty.
Authorization expired; both backend and profile remain blocked by default.
Original/protected source snapshots are unchanged, temporary staging is empty.
No generated Python ran on Windows, no new model request ran and no source change
was applied. **58/58 post-run focused regressions passed in 4.637 seconds**, under
the existing resource gate and serialized regression workload guard.

Complete raw probes, transport results, per-call observations, grades and closure
are preserved in `evaluations/runs/complete_noop_functional_result.json` and
`complete_noop_functional_closure.json`. Native result SHA-256:
`b275e2c2fdbd23a0024bd27989d93db19bf99ec932d3acac62ced94f17fb7e16`.
The one-use launcher/consumed marker are retained for audit and must not be rerun.
Post-run resource and regression logs are retained alongside the results.

This demonstrates functional correctness on the fixed cases of the Qwen3-generated
early return integrated with existing trusted storage/CLI code. It establishes
neither whole-project authorship nor general coding reliability. Real disk-full
and failure-during-replacement behavior remain outside the controlled save-hook
test. Next prepare an exact, reversible one-file application review; application
requires separate approval, with no additional execution included.

The implementation and execution proposals below are retained as historical scope.
Their separate approvals are consumed, not permission for another batch.

## Implemented after separate offline approval

The disabled binding is implemented in
[`task_manager_complete_profile.py`](../../../evaluations/task_manager_complete_profile.py),
with a fixed container-only completion observer in
[`task_manager_complete_fault_worker.py`](../../../evaluations/task_manager_complete_fault_worker.py).
Historical profiles, shared filesystem decisions and Docker transport were not
modified. The new test module is included in the active regression inventory.

**58/58 focused checks passed in 6.955 seconds**, including the existing rename,
CLI and storage profiles and regression-inventory tests. Thirteen new test methods
cover all nine synthetic result frames, rejected source/manifest/worker identities,
unsafe or incomplete jobs, malformed/falsified observations, exact return types,
save counts/arguments/error identity, JSON bytes/order/fields, repeated-call grading,
runtime-verification/cleanup failures and stable program identities across Python
hash seeds. Worker programs were parsed/compiled as text, never invoked; all
functional-looking observations in these tests were synthetic, not candidate output.

Profile identity:
`ddb24efa3f6c279ad5b8bed0dc37fbb4a21742b62e8c4f389517143e1c36783d`.
Frozen execution packet: `evaluations/runs/complete_noop_execution_review.json`,
SHA-256 `6e350d2a984d05f5d90cd2461adc4e1f0542532e4a061ff566c2bf729245313e`.
The packet includes nine fixed jobs, their programs/identities and the independent
host-side manifest. Execution remains unauthorized. All candidate hashes and
original/protected source snapshots reverified, temporary staging empty. No Docker
contact, candidate execution, source application or new generation occurred.
No full-suite run or real runtime-isolation verification is claimed in this stage.
Readiness, focused-test log and offline closure are retained under
`evaluations/runs/complete_binding_readiness.json`, `complete_binding_regressions.log`
and `complete_noop_binding_result.json`.

### Proposed next execution approval

Exactly nine Docker-only jobs / ten calls, using only the frozen packet and these
two candidate hashes, with no retries or source application. Before any candidate
execution, require fresh Docker host readiness (2 GiB RAM / 4 GiB commit headroom),
the approved pinned image, exact source/manifest/profile identities, definitive
container inventory and all eleven mandatory fresh behavioral isolation probes.
Require existing before/after runtime evidence for every job; stop on any mandatory
failure or unexplained runtime/protocol error and preserve raw evidence first.
An injected OSError is an expected observation only for the pending API case.
Require final verified cleanup and default-disabled execution after completion/abort.

Limitations: offline tests cannot establish real container behavior or candidate
functional correctness. The controlled save hook tests error propagation before
writing; it does not simulate disk exhaustion or failure during atomic replacement.
The profile authorizes only this exact module pair and the fixed cases, not general
Python execution. Candidate execution requires a separate explicit user approval.

The proposal below is retained as the reviewed implementation scope; its original
approval request has been satisfied by the user's offline-only authorization.

Prepared 2026-11-01 after the approved generation request. This review does not
authorize execution or change any policy. No new live request is needed.

## Verified identities

Preserved Qwen3 storage candidate SHA-256:
`5c6fa8835332283a9f74733de2d9096145a3c2f48dfe608d4fd4b6ffc4f75288`.
Trusted unchanged main.py SHA-256:
`3b5937ef8379083bfc8507f4364345e05c57fe0beb36592cbd25a48f8667b3dd`.
The README is retained evidence and will not be supplied as executable input.

The candidate differs only by the already-completed early return. It includes
previously trusted surrounding code and the separately delivered rename feature;
this is not an independently generated whole module or complete project.

Native report SHA-256:
`c2235d72faba92b8784d32b988e6c964019286bb0f551b912a1b8de901fa8c97`.
Unchanged [acceptance data](acceptance.json) SHA-256:
`dd865376a34566208f7f5705ae8805043e8524d574311afb2bcdcbb2c8f249e2`.
The machine-readable proposed scope and existing dependency hashes are retained in
`evaluations/runs/complete_noop_binding_review.json`, SHA-256
`b926aff4b6a38e3a5810e08539692e668508eee77c64c9ceebbd3ba45940571e`.
These are review data, not executable jobs or authorization tokens.

## Smallest implementation proposed for approval

Add a separate, disabled-by-default exact-hash binding, leaving the historical
rename binding and shared security components unchanged. Reuse the existing CLI
worker by replacing only its uniquely matched source-hash/profile constants after
verifying its original identity, following the existing rename profile pattern.
Reuse host transport-evidence validation and CLI grading; bind the acceptance file,
worker dependencies, Docker backend and approved image into the profile identity.
Do not add a general candidate registry, method allowlist or native execution path.

Adapt the existing fixed rename save-failure observer into container-only text
calling only `complete_task(target, fixed_task_id)`. Retain its identity checks,
fixed input checks, original-error identity observation, save-call argument capture,
restoration of the save binding and bounded output. Support only these two fixed
API cases, selected by their pinned case IDs:

- Pending task: one attempted save with the complete correctly updated list and
  correct target, original injected OSError propagated, no success return, original
  persisted bytes unchanged.
- Already-completed task: return exactly True, zero save calls, no exception and
  unchanged persisted bytes, even with the same failing save hook installed.

Grading remains on the host using pinned expectations. The candidate cannot select
the invoked function, file path, injected failure or expected result. Missing,
malformed or inconsistent output fails closed. API Boolean returns must be exact
Booleans, not integer lookalikes. CLI outputs remain untrusted observations.

The seven fixed CLI jobs contain eight calls: pending preservation, already-done
byte preservation, repeated completion, missing ID, missing file, empty storage
and rename regression. Together with the API observations, the proposed eventual
execution scope is **nine jobs / ten calls**, with no changed expectations.

## Security boundary and offline tests

Only the two exact source identities are permitted. Filesystem access remains
restricted by the unchanged test-root audit decisions and disposable Linux
container. Preserve the pinned image, non-root UID, network denial, no host mounts,
read-only root, capabilities/seccomp restrictions, resource and output limits,
timeout, independent before/after verification and forced cleanup. AST validation
and Python audit hooks alone are not a sandbox or proof of isolation.

Implementation testing will use synthetic worker frames, mocks and trusted text
fixtures only. Cover valid observations for all nine cases, changed source or case
hashes, extra files/operations, incomplete jobs, modified worker/program identities,
missing or falsified observations, malformed return types, incorrect save counts,
wrong payload/target, swallowed/replaced failures and runtime-policy mismatches.
Building or compiling worker text is not permission to invoke it on Windows.
The public execution entry point must remain blocked, with no persistent enabling.

## Actual review results and next decision

All retained candidate hashes and original/protected source snapshots reverified.
The current rename profile correctly rejected this candidate with
`Rename source hash mismatch: storage.py`; that rejection must remain intact.
The seven CLI cases/eight calls and two API cases match the frozen inventory.
Temporary staging is empty. No candidate, Docker job, model request or test suite
ran in this documentation-only review; the preceding 64/64 post-generation checks
are historical evidence, not a new run.

**Approval requested: offline implementation and mocked testing of this binding
only.** Adding a candidate identity to an execution profile crosses the standing
execution-policy boundary, even when disabled, so it is reviewed before changing
code. This is an application of the user's approval boundary, not a tool failure.
After validated implementation, present the exact final job packet for separate
Docker execution approval. Source application is a further separate decision.
