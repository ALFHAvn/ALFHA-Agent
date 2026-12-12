# Pending-list exact-hash validation profile — offline implementation

Implemented under the user's offline-only approval of
`PENDING_VALIDATION_REVIEW.md` at `bb3a031`. Native execution is still blocked.
No candidate, draft unittest, direct CLI call, real isolation probe or live model
request ran during implementation. Mock grading is not functional test evidence.

## Source and case boundary

`evaluations/task_manager_pending_profile.py` accepts exactly two source texts:

| Source | SHA-256 |
| --- | --- |
| main.py | 7914fe0ff5ace79cba3ff7a1f60e5aa79233dc85e0937f84bca238eef7cccef1 |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |

These are the hand-authored pending-list reference and previously reviewed storage
implementation, not a successful Qwen3 candidate. No test/README modules, arbitrary
imports, argv, paths, worker text or Docker options are accepted as inputs.
`execute(...)` always returns blocked, regardless of arguments. No native CLI,
environment override, persistent permit or new execution path was introduced.

Host-only expected results remain the eight fixed cases/nine calls in
`pending_cli_cases.json`, byte-pinned to
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`.
Input-only fixtures/commands are separately defined in `fixed_cli_inputs()` and
must match the manifest exactly. Formatting or source/template drift fails closed;
there is no automatic normalization or repinning. Fresh manifest parsing avoids
shared mutable expected-result state.

## Worker reuse and job identity

The existing worker file is never modified, imported or executed on the host.
It must match base SHA-256
`ef2e587fc91e50ea0bf9f639777c88a2537e600da0845d02053549ac51e7a827`.
`worker_text()` changes only the old main.py hash and profile-name literals in
memory, each required to occur exactly once. The new profile identifier is
`reviewed-task-manager-pending-cli-v1`. The two-source whitelist and existing
container/audit setup otherwise stay identical. Tests exercise byte drift, an
oversized template, and missing/ambiguous literal rejection.

Only trusted audit-hook source, the materialized worker, the fixed input-only
function and the reviewed request are assembled. Expected answers/grading are not
included. Generated job programs are data; no builder or validator executes them.
The worker's original Linux/UID/container marker, source hashes, request schema,
fixed inputs, in-memory module binding, bounded capture and scratch observation
checks remain in the materialized program.

Each job binds exact request fields, source bytes/hashes, fixed case inputs, nonce,
complete reconstructed program/hash, base-worker hash, profile digest and pinned
image. The profile digest includes the new module, base worker, fixed manifest and
existing verification/transport/audit/image sources. Caller changes or missing
fields fail validation. Saving or rebuilding a job never grants execution.

## Independent host grading

The profile reuses the unchanged existing CLI `_transport_evidence` helper for
complete probe identities, before/after isolation agreement, raw container command,
configuration/state, output and cleanup checks. It does not retry inspection or
interpret unavailable evidence as success.

The grader strictly validates the bounded JSON frame and its identities/types,
then checks actual return codes, stdout/stderr, exceptions, storage existence,
byte preservation or full updated JSON and exact final scratch entries. Both
completion/list observations are checked. A forged pass field is rejected, not
trusted. Shared captured output is limited to eight KiB across the whole job;
storage remains at most 16 KiB per observation and transport/frame at most 64 KiB.

Failure domains remain separate: job_policy, runtime_verification, result_protocol,
runtime and functional_assertion. Passed mock frames establish grader behavior,
not that real code executed or that supplied evidence is authentic. The existing
runtime probe/transport infrastructure and a separately authorized operator must
provide actual fresh evidence for any later native run.

## Isolation unchanged

Same approved digest-pinned Python image, non-root UID/GID 65534, no network,
read-only root, cap-drop ALL, no-new-privileges, required seccomp, no host mounts,
Docker socket, credentials or caller environment. Same one-CPU/one-CPU-second,
256 MiB, PID 16, two-second wall, one-MiB tmpfs/shared-memory limits and forced
cleanup. Only the private container-local tasks.json scratch directory is allowed
by the unchanged supplemental audit hook. This remains exact-reviewed-code
validation, not an arbitrary Python sandbox guarantee.

The historical intermittent runtime-verification anomaly remains unexplained;
this offline profile change does not resolve it. Any recurrence or missing
mandatory runtime evidence must stop a future invocation and preserve the full
failure object. Passing mocks or accepting Docker options is not runtime proof.

No source application, original project modification or controller/default-model/
six-operation-budget change. The external fourteen-method unittest draft remains
unexecuted and is not an allowed profile input. OS process CLI launch, installation,
fresh add behavior and exhaustive correctness are outside these fixed cases.

## Deterministic verification

Nineteen new test methods in `test_task_manager_pending_profile.py` use trusted
source fixtures and synthetic observation/inspection frames only. They cover all
eight jobs/nine calls, exact worker materialization, changed sources/extra modules,
fixed-argument and manifest checks, program/image/profile identity, default denial,
missing probes/unsafe inspections, timeout/cleanup failures, forged output, storage
and shared-output bounds, per-call state grading and mutation isolation.
The old CLI profile continues rejecting this candidate, and its original profile
digest remains unchanged. Worker/candidate modules never import on the host.

The initial focused run exposed two test-helper errors when synthetic observations
were built from intentionally invalid jobs. The helper now supplies valid raw
evidence independently of malformed policy inputs; the errors never reached the
production validator. Initial logs remain preserved, not overwritten. The corrected
focused run passed **49/49** new/old profile tests. Full-suite outcome is recorded
in the completion evidence below; no passing result is inferred from this subset.

## Native execution remains a separate decision

Before asking to run the eight jobs, freeze/review the implemented profile digest
and source/case identities. A fresh invocation would require explicit approval,
readiness and definitive Docker inventory, all eleven fresh mandatory probes,
strict pre/post runtime verification for every job, stop-on-failure behavior,
no retry, forced cleanup and an expired one-use grant. Do not acquire an outer
workload lock around the existing transport's own guard. No such invocation is
authorized or enabled by this offline implementation.

## Completion evidence

- Corrected focused run: **49/49** passed, including nineteen new pending-profile
  methods and unchanged existing CLI/storage-profile tests.
- Full registered suite: **838/838 passed in 1242.521 seconds** under serialized
  resource readiness. Log `evaluations/runs/pending_profile_full_regressions.log`,
  SHA-256 `7dae245c93944d7d5dc05294b7bf49d1170bf4a9d60de214d57c2d73c28ecbaf`.
  Counts overlap; they are not added. Fixture stdout mentioning model tasks,
  probes or expected CLI errors is simulated test behavior, not native execution.
- Existing CLI profile/worker, filesystem guard, transport, storage profile and
  execution-policy files remained byte-identical. Both pilot sources matched
  reviewed hashes; pending baseline clean, delivered pilot only its prior
  storage.py modification. Final Git staging inventory was empty.
- Actual native model requests, candidate jobs and isolation probes: **zero**.
  No Docker readiness/inventory was queried in this offline milestone. Mock
  results make no claim about current Docker availability or isolation.

New implemented profile digest:
`9d124a9a8899a37147948b5b62050c71a187af7f98b7959b7303f23a853b171f`.
The exact eight-job review packet is
`evaluations/runs/pending_profile_execution_review.json`, SHA-256
`7004c86bcdd31d47e63dbbb5d7cc35ca055c13f36343cb9284406aeaabb4c0a9`.
Its eight programs were reconstructed, policy-validated and parsed as data only;
they are 11,511–11,759 bytes, below the unchanged 100,000-byte program cap.
Their nonces/hashes are previews, not permits. Native execution remains blocked.

The offline implementation approval has been fulfilled; it grants no candidate
execution. A separate proposed invocation would allow only these eight fixed
jobs/nine direct calls, preceded by all eleven fresh mandatory probes, no retries,
stop on mandatory verification failure, exact evidence preservation and verified
cleanup. No unittest, model generation or source application is included.

## Subsequent separately approved native invocation

At `128d345`, one invocation passed eleven fresh probes and eight jobs/nine direct
calls in memory. No retries or source application. Authorization expired and final
container/staging inventories were empty. Saved JSON replay is rejected because
policy.host_mounts loses its tuple type; no normalization or validator relaxation.
See `PENDING_NATIVE_RESULTS.md` for evidence and limitations. 50/50 focused post-run
tests passed, including a new fail-closed replay regression. The prior 838/838 full
suite predates that added regression. Default native execution remains blocked.
