# Coder persistence validation binding — offline approval required

Historical approval request: offline implementation was subsequently approved.
Current results and separate pending execution scope are in CODER_BINDING_STATUS.md.

The Coder 3B correction passes independent static review. Functional behavior is
unmeasured. This review proposes a narrow binding; it does not implement policy,
authorize execution, or apply source changes.

## Exact candidate

Only storage.py, SHA256
`611d8064916f4e8e04bacfb62870cdd49709ec8c7a176f84a380233409216799`.
Exact bytes are preserved in evaluations/runs/persistence_coder_storage.py.txt
and the original complete generation report. Both were rehashed and compared.
Do not reconstruct bytes from a diff or accept a caller-supplied trusted hash.

The generated function loads tasks, finds an exact ID, changes only completed,
saves through the original helper and returns True; missing IDs return False.
Original helpers/imports were unchanged. The inherited ValueError handler
surrounds saving and could mask a save ValueError. Do not silently edit it.
The fixed cases below do not establish arbitrary save-error or crash durability.

## Unchanged acceptance

Reuse evaluations/focused_persistence_acceptance.json, SHA256
`e299fd25285570d86a5486d6097c45fbb47069caa76dc0df33d84130a8a60e01`.
All nine input fixtures, expected observations and call sequences were compared
against the existing storage case provider and match exactly:

| Case | Calls | Required observations |
| --- | --- | --- |
| complete | 1 | True, persisted matched flag, preserved other fields/tasks/order |
| repeated | 3 | True each time, stable stored state |
| already_complete | 1 | True, retained completed state |
| missing | 1 | False, unchanged bytes |
| case_sensitive | 1 | False for different case, unchanged bytes |
| empty | 1 | False, unchanged empty storage |
| absent | 1 | False, no storage creation |
| invalid_json | 1 | ValueError, unchanged bytes |
| invalid_shape | 1 | ValueError, unchanged bytes |

Nine future Docker jobs, eleven direct complete_task calls. No CLI, main.py,
unittest module or README execution. Host expected answers and grading stay
outside candidate control. No additional cases or relaxed assertions are proposed.

## Proposed offline implementation boundary

The existing reviewed-source profile rejects this candidate's storage hash. Its
hand-authored hash and historical evidence must remain untouched. As documented
in DELIVERY_REVIEW.md, this is an execution-policy exception requiring explicit
approval before implementation/integration; generation approval does not cover it.

After offline-only approval, add the smallest separate, disabled-by-default binding
for this exact storage.py hash and nine fixed inputs. No general trusted-hash
registry, arbitrary modules, runtime global patching or new execution framework.
Reuse the reviewed storage worker scaffold and strict host observation grading.
If a small pure grading extraction is needed, preserve existing profile behavior
and test both bindings. Keep candidate code untouched and give the new binding
its own profile identity, worker/program pins and fixed input validation.

Only container-local per-job /tmp scratch for tasks.json and the existing save
helper's temporary file operations are permitted. Retain the existing filesystem
audit; it is supplemental containment, not a general Python sandbox. No host
mounts, credentials, network, subprocesses or expanded imports/operations.
Keep pinned image python@sha256:2ed6491b93cd49272ee6de2b5a38440c3448360322c089fc23e370722d74179d,
non-root, read-only root, dropped capabilities, no-new-privileges/seccomp,
CPU/memory/PID/time/output limits and cleanup unchanged.

Develop with mocks and trusted fixtures only. Cover changed/missing/extra source,
wrong hashes/profile/cases, worker drift, malformed/forged observations, unsafe
paths, incomplete verification and disabled native execution. Do not import,
execute or run tests from the preserved candidate on Windows or Docker during
offline implementation. No live generation or source application is included.

## Later execution requires separate approval

Only after the binding is implemented and tested, present its exact program and
profile hashes with these nine jobs for a new execution approval. Require fresh
Docker 2 GiB RAM/4 GiB commit readiness, all eleven mandatory isolation probes,
pinned image, exact candidate/manifest identity and runtime verification. Do not
reuse old probe results. Stop on failure, never retry jobs, expire authorization,
and verify final inventory/staging/source integrity. No execution is authorized now.

## Actual preparation checks

Review packet: evaluations/runs/persistence_coder_binding_review.json, SHA256
`9c4962065c53cafafe8bef3cd002f5df428301186b0392461a78a6bd182e9bb9`.
It contains exact candidate bytes, unchanged cases and disabled approval flags.
Reference worker SHA256 is
`058799276824daceabe0ba29888d1d87ca2e99ebc1d8cb8b21059d7ef844d3cc`.

Lightweight checks confirmed original report/snapshot hashes, all fixed cases,
reference provider identity, specific rejection of the new storage hash and
blocked default execute. All five protected source snapshots matched and staging
was empty. No policy/runtime code changed; no regressions were rerun for this
documentation/data-only review. The previous 65/65 result remains historical.
No fresh Docker security or functional result is claimed.
