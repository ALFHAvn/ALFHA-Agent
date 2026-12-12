# Exact-source Task Manager validation profile

Implemented under the user's offline-only policy-development approval at
`099cf1a`. **Native execution remains disabled.** No candidate/Docker execution or
model generation occurred during this implementation.

## Concrete scope

`evaluations/task_manager_profile.py` builds fixed container programs and grades
observations. `execute(...)` always returns blocked. No CLI, model tool, environment
switch or saved permit enables native execution. A separately authorized, reviewed
one-use operator invocation would have to use the existing verified Docker backend
with these exact jobs; no such native invocation has been issued here.

`validate_files` accepts only the four reviewed filenames and exact UTF-8 hashes:

| File | SHA256 |
| --- | --- |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |
| test_storage.py | 4cdfbc07918b18a9ee66dceb4bb3d37a18d82b127e137f7fb0989717b2ce010c |
| main.py | 1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c |
| README.md | a347ad7baa50b19980fc704c2b0168867e675156e122e3d17339c1aed43998e1 |

Only reviewed storage source is sent to the driver. Test/main/README hashes bind
the review package; those files are not executed by this profile. In particular,
the 12 drafted unittest methods remain unexecuted. This is the hand-authored
fallback, not the failed Qwen3 candidate. Changing any byte, adding a filename or
supplying another task/path fails. There is no caller-provided trusted-hash list,
Docker argument or arbitrary-source interface. The pure-function policy, dormant
AST prototype, existing backend and interactive controller are unchanged.

## Execution boundary (implemented source, not runtime-verified)

`task_manager_worker.py` is read as text on Windows and never imported/called
there. Future execution requires Linux, UID 65534 and container marker checks,
plus all existing backend isolation verification. The worker rechecks the fixed
storage hash before loading it. The complete module is reviewed/pinned; this is
not permission to execute arbitrary Python that passes an AST filter.

The trusted driver creates one private /tmp directory, initializes only its fixed
tasks.json fixture, and invokes only complete_task against that target. It installs
a supplemental audit guard for data opens, removal, rename and directory operations.
Canonical paths must stay inside that directory. Links, directory descriptors,
process/network operations and unsupported audited OS operations are denied.
Trusted stdlib imports/bootstrap setup precede candidate execution; no project,
credential, Docker socket or host-directory mounts are introduced.

The audit hook is defense in depth, not a complete OS-level filesystem sandbox:
not every Python metadata operation produces an audit event. The security boundary
also relies on accepting only these exact reviewed bytes and fixed driver inputs,
plus Docker's existing kernel/host isolation. The approved module uses ordinary
stdlib/builtins; arbitrary candidates and a generic helper-capability extension
are not accepted. This profile is unsuitable for
other code without a new explicit source/security review. Actual audit/runtime
compatibility remains unverified until separately approved Docker checks run.

Root filesystem, network, user, capabilities, seccomp, CPU/memory/PID, wall-time,
tmpfs, output and cleanup limits remain exactly ContainerPolicy's existing values.
Each job is a separate disposable container; no host cleanup or recursive host
file operations occur. Container destruction owns scratch cleanup. Limits are not
increased if initialization or fsync proves too slow; that must abort and be reported.

## Fixed observations and trusted grading

Nine jobs cover completion with unknown fields/title/order preservation, repeated
completion (three calls), already-completed state, missing ID, case mismatch,
empty storage, absent storage, invalid JSON and invalid shape. There are eleven
function invocations across those jobs. Job inputs contain only source, fixture
bytes, IDs and identity—not expected answers. Each file/observation is bounded to
16 KiB; stdout/stderr retain the transport's 64 KiB cap. Job program size uses
the existing 100,000-byte transport bound.

The host independently compares exact bool return types, ValueError classification,
actual file bytes/existence, decoded JSON state and unexpected scratch leftovers.
Missing/invalid cases compare exact bytes; found/repeated cases compare typed JSON
state. State observations do not provide syscall-level proof that no same-byte
write occurred. The reviewed source also matters to that requirement.

Strict JSON rejects duplicates/nonfinite values, extra frames/fields, wrong IDs,
missing rows and malformed bytes. Runtime exceptions, failed assertions and
transport/protocol errors are separate outcomes. Exit/output/timeout, inspected
container settings and current pre/post identity evidence must all be complete;
all 11 mandatory probes need evidence. No inspection retry is added.

Profile identity binds driver/guard/host code, existing backend/transport/probes,
image manifest, reviewed source hashes and pinned image. Reconstructed program and
fixed vector inputs must match exactly; a changed program with a recomputed hash
still fails. Report-shape checks are consistency checks, not cryptographic proof
of stdout or security. Only a trusted operator invoking the real backend can supply
actual runtime evidence; model reports never create authority.

## Offline testing and remaining work

MockPermit and simulate are simulation-only. Permits are in-memory, job/profile-
bound, single-use, expire after 60 seconds, and never authorize native transport.
Every simulated result states candidate_executed=false and mock-only correctness.
Default execute remains blocked even with a mock permit or saved report.

Initial focused run: 54/55 passed; one expired-permit result lacked a top-level
status. Corrected and then expanded validation: 73/73 focused tests passed. Tests
cover hashes/file sets, job/vector mutation, permit expiry/replay, image/policy/
inspection/exit mismatches, missing evidence, timeouts, cleanup, spoofed/malformed
observations and scoped filesystem decisions. Filesystem tests call pure audit
decision functions with simulated paths; they do not establish kernel enforcement.

Evidence: `evaluations/runs/task_manager_profile_tests.log`, corrected/final logs,
readiness records and `task_manager_profile_execution_review.json`. The latter
contains the exact nine planned jobs and profile hash, but no execution grant.
No jobs or security probes have run for this profile. Candidate functional behavior
and runtime filesystem restrictions remain unverified. Separate approval is needed
before executing the preserved draft; fresh mandatory probes/runtime checks must
pass, and any failure must stop without retry or permission expansion.

Full integration regression result: **766/766 passed** in 1224.879 seconds through
the existing resource-gated runner. Evidence:
`evaluations/runs/task_manager_profile_full_regressions.log`. No broader test run
invoked this candidate or Docker jobs. Final preparation also parsed all nine
container programs to AST and revalidated their exact source/vector/profile bindings;
no program was executed. Host expectations are recorded separately in the execution
review and are not included in worker requests.
