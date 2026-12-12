# Restricted storage validation — design for security review

Status: **not implemented, not approved for execution**. Prepared 2026-10-25.
Offline review is recorded in `STORAGE_SECURITY_REVIEW.md`; integration remains
blocked pending helper-reference enforcement and runtime/grading evidence.
No policy, worker, profile, container setting or source application changes are
made by this design. It creates no generation/execution grant or runtime plan.

## Problem and limited claim

The present evaluator supports fixed pure-function profiles. It cannot execute
the storage module; imports, extra functions and load/save calls are rejected.
Docker being available does not remove that policy boundary. Do not broaden the
global allowlist or bypass its rejection.

Propose a separate, fixed storage-capability profile for a hash-bound candidate
function plus hash-pinned, unchanged baseline helpers. First verify the full
candidate bytes and original baseline, and prove that only the authorized function
range changed. Extract the exact function source without rewriting or dedenting it.
Do not execute/import the full candidate module. Reject changed imports/helpers,
wrong signatures, nested APIs, unsupported function syntax or missing evidence.

The candidate function would execute only in the restricted Linux container.
Trusted bootstrap code provides the existing load_tasks/save_tasks implementations
from reviewed baseline source, with explicit imports in their private trusted
namespace. Host-side code reads/hashes/parses source only. No candidate code runs
on Windows. A pass could establish the approved function's behavior with these
real JSON helpers on fixed cases; it would not validate arbitrary module import,
the CLI, user repositories, generated tests or general coding competence.

Initial possible candidate is the separate hand-authored draft, SHA256
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
It is not Qwen3 output. Naming it here does not approve it or establish a final
candidate set. A future execution review must freeze exact candidate, helper,
profile, bootstrap and case-manifest hashes.

## Capability boundary to review

The function receives a logical JSON scalar such as `"fixture"` as its path
argument. It never receives a host path, real container path, file object or module.
Two wrappers accept that exact type/token and invoke the trusted helpers against
one bootstrap-owned temporary JSON target. Any other token, type or arity fails.

The new profile would retain the existing single-function AST subset and permit
only direct calls to those wrappers in addition to existing pure builtins. No
candidate imports, open/Path, module access, reflection, dynamic code, classes,
filesystem methods, helper extraction/aliasing or redefinition. Reserved helper
names must not appear as parameters, assignment targets or values outside a
direct allowed call. Restrict signature/decorators/defaults/annotations as today.
Do not accidentally grant this capability to existing task IDs or the string
profile. This proposal is a policy extension requiring separate review, even
though the global profile would remain unchanged.

AST rules alone are not a sandbox or proof against namespace escape. Wrappers
are Python objects backed by privileged helper namespaces, so reflection,
aliasing, shadowing, exception/frame access and attribute-chain bypasses are
mandatory adversarial review targets. If isolation of these capabilities cannot
be established, do not implement or execute this design. An ordinary same-UID
child process is not an independent integrity boundary by itself.

## Container-local fixture storage

Keep the current exact image pin and every existing isolation/resource setting:
network none; UID/GID 65534; read-only root; no capabilities; no-new-privileges;
default-or-stronger seccomp; private namespaces; no host mounts/socket/credentials;
256 MiB memory/no extra swap; one CPU; one second CPU time; 16 PIDs; two-second
wall limit; 1 MiB tmpfs; 64 KiB output and existing file/descriptor limits. Current
ContainerPolicy is authoritative. If these limits are insufficient, fail closed
and report it, rather than silently increasing them.

Trusted bootstrap creates a fresh private directory under container /tmp using
exclusive creation. Only the bootstrap knows its actual path. Initialize one
tasks.json from bounded trusted fixture bytes or leave it absent as specified.
No directory/archive names or real paths come from the candidate. No symlink,
hardlink, mount, external path or sibling file API is exposed. Verify file identity
and regular-file status before/after operations, and account for the helper's
temporary-file/replace lifecycle. Do not simply resolve a candidate-supplied path.

Proposed per-case data bounds for review: fixture/result file at most 16 KiB;
at most 64 tasks; plain JSON depth at most 16 and 4096 nodes; at most 16 helper
calls per invocation. Validate plain values before serialization, without invoking
candidate coercion hooks. Counts, bytes and wrapper observations are trusted
bootstrap data, not candidate-supplied success fields. Exceeding a bound fails the
case. These proposed bounds are not currently enforced or verified.

One disposable container per case keeps filesystem state and resource accounting
separate. A sequence case may make its fixed repeated calls within that container.
No retries. Existing transport must forcibly clean timed-out owned containers and
definitively verify absence. Missing/inconsistent runtime inspection or cleanup
evidence aborts the authorized run immediately; never infer success from timeout.

## Trusted observations and grading

Host retains expected answers and grading decisions. Candidate receives only
initial fixture data via the wrappers, the logical token and case arguments; no
expected results, reports, grading callbacks, host files or credentials.

Bootstrap captures strict return type/value, actual target existence/bytes,
exception classification and wrapper-call observations after candidate control
returns. Expected outcomes must not be placed in candidate globals. Workers emit
bounded, ordered structured observations with request/case identities. Candidate
stdout/stderr, extra frames and claimed pass/fail values remain untrusted. The
host validates schema/order/identity/completion and grades observations independently.

Do not claim cryptographic authentication of worker stdout. The architecture must
demonstrate that allowed candidate capabilities cannot reach emit, worker state,
process streams, request metadata or grading expectations. Malformed, spoofed,
partial, oversized or unexpected output fails closed. Missing trusted observations
are execution/protocol failures, not false assertions or passed vectors.

## Proposed deterministic cases (not an execution manifest)

| Case | Fixture and operation | Host-side expected observations |
| --- | --- | --- |
| Matched middle task | Three distinct IDs; target has whitespace title and nested unknown fields | Exact True; only target completed changes to True; JSON reload preserves every other value and order |
| Already completed | Target already True | Exact True; decoded JSON state unchanged |
| Existing missing ID | Valid stored tasks; absent ID | Exact False; exact bytes unchanged; no write |
| Case-sensitive mismatch | Stored `Exact`, requested `exact` | Exact False; bytes unchanged; no write |
| Empty existing list | Existing [] file | Exact False; bytes unchanged; no write |
| Absent storage | No target file | Exact False; target remains absent; no write |
| Invalid JSON/shape | Separate fixed `{` and `{}` subcases | Expected ValueError family from helper; same bytes; no overwrite |
| Repeated completion | Fixed sequence on one valid target | Exact True each time; persisted completed=True state after every call; unrelated data unchanged |

There are eight scenario groups above, with two independent invalid-storage
subcases, not an approved count of jobs/vectors. A future manifest must enumerate
exact immutable inputs/expected results and resource scope before approval. Do not
silently require byte-identical already-completed files: the business request
requires unchanged state there; missing/invalid cases require no modifications.

## Required evidence before any candidate authorization

1. Separate design/security review accepts the capability and grading boundaries.
2. Deterministic host tests reject changed candidate/helper/profile hashes, bad
   schemas, wrong tokens/arity, path traversal, missing observations and stale grants.
3. Adversarial tests cover helper aliasing/rebinding/reflection, namespace leakage,
   candidate result forgery, extra output, file/link identity attacks, oversized
   storage, loops, timeouts and cleanup. No destructive host tests.
4. Controlled trusted reference-code integration demonstrates real JSON reads,
   writes, missing files, error preservation and every security property under
   unchanged Docker limits. Re-run all 11 mandatory fresh isolation probes before
   any separately approved candidate execution. Containers accepting options is
   not sufficient evidence.
5. Report actual results, unresolved risks and new hashes. Keep execution disabled
   if any mandatory property is unverified. Only then present exact candidate jobs
   for a fresh explicit execution approval; approvals expire on completion/abort.

These gates are unimplemented requirements, not completed checks. Historical
Docker probe passes do not verify this new capability profile. No execution
approval is requested at the design stage.

## Current validation status

Documentation-only change: no regression or integration tests were run for this
design. Existing unsupported-storage rejection remains unchanged; the previous
compatibility milestone passed 42/42 focused tests. Current candidate behavior
remains functionally untested. Next decision is security review of this design,
not another model benchmark or permission to apply source changes.
