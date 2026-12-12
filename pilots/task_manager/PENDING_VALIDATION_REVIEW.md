# Proposed exact-hash pending-list validation profile

2026-10-26. **Design/data preparation only. No execution policy changed.**
The candidate is an assistant-hand-authored reference, not Qwen3 completion.
This review requests offline implementation approval, not candidate execution.

## Exact executable scope

Only two module texts, supplied from retained review data, would be permitted:

| Module | SHA-256 |
| --- | --- |
| main.py | 7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1 |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |

No unittest module, README, model candidate, arbitrary module/import root, argv,
source path, filesystem root or Docker option becomes caller-selectable. Source
projects remain unchanged. No module guard or OS subprocess CLI launch is proposed;
the worker calls only direct main(argv) with a fixed private --file target.

## Eight fixed jobs, nine CLI calls

`pending_cli_cases.json` is the host-only expected-result manifest, SHA-256
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`.
The mixed fixture has pending b/" Beta ", completed a/"Alpha", pending c/"Gamma",
and an unknown extra field on b. Its noncanonical whitespace is intentional.

| Case | Fixed command(s) after private --file | Required observation |
| --- | --- | --- |
| mixed_pending | list --pending | 0; `[ ] b  Beta \n[ ] c Gamma\n`; exact bytes preserved |
| plain_list | list | 0; all three original-order lines including `[x] a Alpha`; bytes preserved |
| all_completed | list --pending | 0; empty stdout; completed fixture bytes preserved |
| empty_storage | list --pending | 0; empty stdout; whitespace-formatted empty JSON bytes preserved |
| absent_storage | list --pending | 0; empty stdout; tasks.json remains absent |
| malformed_json | list --pending | 2; fixed JSON error output for `{`; invalid bytes preserved |
| invalid_shape | list --pending | 2; exact existing shape-error message for `{}`; bytes preserved |
| complete_then_pending | complete b; list --pending | 0/0; Completed: b then only c; b.completed changes to True, all other fields/tasks/order preserved |

Every call requires empty stderr, no unexpected exception and the correct file
existence/state. Final scratch entries must be exactly tasks.json or empty for
absent storage. Completion has two observations with the same expected updated
JSON, so both can use the existing per-case grading approach. No random add-ID
protocol is introduced. Fresh add-command behavior, full unittest execution,
OS-level launch/packaging and exhaustive CLI behavior remain outside this scope.

The malformed JSON case uses a stricter exact expected error string for the pinned
CPython image: `Expecting property name enclosed in double quotes: line 1 column 2
(char 1)` plus LF. This is an expectation, not a newly measured container result.
If observed output differs, report failure; do not normalize or weaken the case.
The external acceptance-test draft permits version-independent error prose and
remains unexecuted. These fixed direct-call checks do not claim it has passed.

## Minimal proposed implementation, after offline approval

Add a separate `reviewed-task-manager-pending-cli-v1` profile with a separate job
identity. Preserve old CLI/storage profiles, case manifests and validators unchanged.
Reuse existing strict transport/inspection verification, filesystem guard and
Docker backend; do not add a new sandbox or general project executor.

The existing container worker is suitable structurally but hardcodes the old CLI
hash/profile. Proposed reuse is explicit trusted template materialization:

1. Require the exact original worker bytes, SHA-256
   `ef2e587fc91e50ea0bf9f639777c88a2537e600da0845d02053549ac51e7a827`.
2. Materialize the new worker text in memory, changing only the reviewed main hash
   and profile literal, each with an exact unique replacement count. Never edit
   the old file, accept caller-controlled replacements or silently repin on drift.
3. Supply a new fixed **input-only** case provider with the same expected function
   name. It includes only the eight fixed fixtures/commands, not expected answers.
4. Bind request, exact sources, case ID, nonce, program text/hash, profile digest,
   base-worker hash, fixed case manifest and image to every job. Reconstruct the
   complete permitted program at validation; mismatch, unknown fields or missing
   evidence fail closed. No arbitrary Python program or extra source is accepted.
5. Host grading reuses existing strict runtime-verification helpers and validates
   the result frame/identities/types/bounds. Grade actual stdout/stderr, direct
   return codes, bytes/JSON, existence and scratch inventory against host-only
   expectations. Keep policy, transport/security, protocol, runtime and assertion
   failures distinct. No candidate-generated success flag is trusted.

This explicitly reviewed new profile is a policy change and is **not implemented
or authorized yet**. Template drift requires review, not flexible patching. If
safe minimal reuse cannot be established in deterministic tests, stop and report
the blocker rather than creating a broader execution interface. `execute()` must
stay blocked; no native CLI flag, environment permit, persistent grant or implicit
authorization is to be added.

## Unchanged execution boundary

The existing approved image remains
`python@sha256:2ed6491b93cd49272ee6de2b5a38440c3448360322c089fc23e370722d74179d`.
Linux non-root 65534:65534, network none, read-only root, cap-drop ALL,
no-new-privileges, required seccomp, no host mounts/socket/credentials, private
namespaces and fixed entrypoint/argv remain mandatory. Existing limits: 256 MiB
memory, one CPU/one CPU-second, PID 16, two-second per-job wall timeout, one MiB
/tmp tmpfs and shared memory, 64 KiB transport output, eight KiB captured CLI
output and 16 KiB storage observations. No limit increases.

Only container-local scratch tasks.json is accessible under the unchanged audit
guard. It is defense in depth, not an arbitrary-Python safety proof. Container
destruction owns cleanup; no host filesystem allowance or recursive deletion.
Expected results and grading remain outside candidate control.

A later, separately approved native invocation would first reverify sources,
manifest, Docker readiness, pinned image and definitive inventory, then run all
eleven fresh mandatory probes before any candidate. Each job requires strict
pre/post runtime verification and forced cleanup, stopping on any mandatory missing,
inconsistent or failing evidence. No retries. Workloads remain serialized without
nested acquisition of the transport's workload lock. Authorization must expire on
completion/abort and final inventory must be definitively empty.

Candidate limits sum to at most sixteen seconds of job wall allowance, excluding
Docker operations, security probes, resource checks and verification overhead.
This is not an elapsed-time promise. Eight disposable containers, sequential,
peak configured candidate memory 256 MiB plus Docker/host overhead; no model load
or generation is needed. Actual readiness has not been checked against Docker
in this preparation, and historical probes do not establish current readiness.

## Verification required for offline implementation

Use trusted fixtures and mocks only. Test exact source/case acceptance; wrong or
missing source hashes, changed template/manifest/image/profile, unknown/extra case
arguments, malformed frame/types, forged pass flags, output/storage bounds,
missing/mismatched inspections, timeouts and cleanup failures. Confirm old profiles
still reject this candidate and all native execution defaults remain blocked.
Do not import or execute either worker/candidate module on the host.

## Actual preparation checks

The eight-case/nine-call data inventory, input/output bounds and selected source
hashes were checked offline. The old CLI profile rejects the new candidate and its
execute entrypoint remains blocked. **14/14 existing mocked CLI-profile regressions
passed** under resource readiness. Those are not tests of an implemented new
profile or functional candidate results. No jobs were built or executed, no probes
or model requests ran, and no source or execution implementation changed.

Evidence: `evaluations/runs/task_manager_pending_validation_proposal_review.json`,
`_readiness.json`, `_regressions.log`. Existing worker/profile/guard/transport file
hashes were checked unchanged. The original and pending pilot state remains intact.

**Approval requested:** offline implementation/testing of this exact disabled-by-
default profile only. Candidate execution, model generation, applying either draft
and any security/resource expansion remain excluded and need separate approval.
