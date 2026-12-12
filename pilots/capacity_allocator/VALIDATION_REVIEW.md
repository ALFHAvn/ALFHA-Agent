# Allocator validation binding: offline implementation validated

## Reviewed identity and existing limitation
The preserved allocator.py snapshot SHA256 is
 a5c2912d280fd9c6a2b8a76dc24d4c6ba3d30fb606bcfd8337d81cf5da801385.
Native report SHA256 is
 4f17de9dd7ab5979e0eaa3f5576b011768ad209945a38dc2cd5a24f40875e99b.
Both were reverified from retained bytes. acceptance.json is unchanged with twelve
fixed vectors, SHA256
 eec00b7f8a06a9ed1ae4415c6959b127f28df879a4111cd857751bb3a7c93728.
The accompanying validation_binding_proposal.json records dependency hashes and
scope for review; it is not a runnable job, execution grant or resume token.

The existing generic worker can describe the two-argument AST contract, but its
host registry deliberately rejects unknown tasks. task_summary_profile separately
binds one exact summary module/function and eight vectors; its paired observer
checks dictionary identity only. Neither profile authorizes this allocator.
Do not replace summary hashes, route this source under a known task ID, monkeypatch
the registry for execution, or infer permission from static policy acceptance.

## Smallest proposed offline change (approval requested)
Add an isolated exact-hash allocator binding and a small paired observer, reusing
existing policy/bootstrap, plain-value limits, host grader and strict transport
verification. Avoid changing generic task registration, existing profiles, AST
allowlists, Docker policy, normal execution gates or interactive agent. The only
supported source is the exact reviewed complete allocator.py; no function slicing,
code normalization, hand repair, extra filenames or user-selected task/function.

The observer may invoke allocate_capacity(capacities,demand) twice per fixed
vector in one candidate namespace. Clone input per call; snapshot each result and
post-call input immediately; retain result references. Observe exact dictionary
and allocations-list types and distinct identities for both calls. Report raw
values/input/identity only, never expected results or pass/fail. Do not put tests,
host paths, expected outputs or grading functions in candidate globals. Existing
bounded safe builtins/AST policy remain unchanged; AST alone is not a sandbox.

Host-side grading must independently check both calls against the unchanged
expected results, exact numeric types/keys, input preservation and both identity
observations. Reject missing/extra/duplicate/out-of-order frames, forged pass
fields, malformed JSON, bool-for-int identities, extra stdout/stderr, timeout,
partial I/O, nonzero exit, oversized data or incomplete runtime/cleanup evidence.
The public execute entry remains blocked; make_job returns data, not authority.
Require exact candidate, acceptance, request, worker/profile and program identities.
Canonicalize trusted policy sets as in the existing summary profile to avoid
hash-seed-dependent program text; never transform candidate bytes.

Mocked tests only: exact binding/positive frames; altered/missing hashes and scope;
changed args/expected manifest; unsupported source/policy; stale/mismatched jobs;
wrong values/input mutations/reused dict/reused list; schema/order/identity errors;
transport, verification, truncation, timeout and cleanup failures; disabled default;
program-text construction without candidate execution. Add the active test module
to the existing explicit regression inventory if a new module is necessary.
Trusted fixtures are data, never a claimed model success. No probes or Docker jobs
are required for this offline implementation stage.

## Proposed later execution scope (NOT approved)
One disposable Docker job, twelve vectors, two calls each: at most24 candidate
calls. Stop on runtime/safety failure without retry. Before execution, separately
freeze the actual worker/job/profile packet and obtain candidate-execution approval.
Then require all11 fresh mandatory behavioral isolation probes, exact candidate/
manifest/image identities and existing2GiB RAM/4GiB commit Docker readiness.
Keep pinned image, network none, non-root, read-only root, cap-drop ALL, NNP/seccomp,
CPU1, memory256MiB, PID16, tmpfs1MiB, output64KiB, wall2s and no host mounts/socket.
Do not change limits to obtain a pass. Capture per-call/vector observations,
independent grades, runtime verification and definitive cleanup; authorization
expires on completion/abort. No execution on Windows or source application.

## Decision and current evidence
The source uses existing allowed arithmetic, list append and min; no broader
Python subset or filesystem access is needed. Adding this exact candidate binding
still expands which source can be prepared for controlled execution, so request
explicit approval before implementation. Execution is a separate later decision.
This review changed no runtime code, policy or registry. Candidate and original
sources unchanged; zero candidate calls/probes/jobs. No regression rerun for this
documentation-only proposal; latest actual result remains62/62 focused checks.
The outcome, if eventually tested, is scaffold-assisted computation only.


## Offline implementation (execution still NOT authorized)

Implemented evaluations/allocator_profile.py and allocator_worker.py. No existing
AST allowlist, worker, task registry, Docker backend or other execution profile
changed. All ten previously recorded unchanged-dependency hashes still match.
The only existing runner change registers test_allocator_profile in active tests.

The profile accepts exactly allocator.py with the reviewed complete-source SHA,
the two fixed parameter names and twelve original inputs. Source, manifest,
request, image, worker/profile and actual program hashes are checked; no user
candidate path, task override, expected answer or trusted-status override is an
execution permit. make_job constructs text/data only; execute always blocks even
if passed approved=True. EXECUTION_ENABLED stays False. No runnable CLI is added.

The observer clones input for each call, snapshots values/input after each call,
retains result references and observes fresh exact dictionaries and allocation
lists (also not aliases of the cloned input). It stops further candidate calls
on any caught runtime failure and emits an explicit partial end count. The host
rejects partial success without an explicit runtime error, preserves unexecuted
counts and gives no whole-suite score on runtime interruption. For complete
observations, both calls must match the independent expected values and unchanged
input, with exact bool/int distinction and identity flags. Host grading reuses
the existing per-call grader and strict before/after transport verifier. Results
and identity flags come only from the hash-bound trusted observer, not a model
grade; expected answers never enter candidate globals or worker requests.

Program text canonicalizes trusted policy-set assignments as the summary profile
does. Cross-process hash-seed tests pass. Worker source and programs are inspected
as text/AST only in tests; the container/candidate modules are not imported on the
host. Existing generic task registration still rejects this new task.

Focused offline validation:60/60 passed (new binding15 tests plus existing summary,
functional worker and inventory checks). Tests include synthetic correct/wrong
pairs, extra/missing/out-of-order/forged data, wrong request/job/candidate/manifest,
policy rejection, default denial, reused dictionaries/lists, altered second calls,
mutated inputs, partial runtime errors, stable program hashes, and unmodified strict
runtime verification using fake Docker inspection records. Synthetic grades do
NOT establish actual candidate results, isolation probes or container execution.

## Prepared execution packet (NOT a grant)
Ignored data file evaluations/runs/allocator_execution_review.json freezes one
job, twelve vectors and at most24 calls, all11 fresh mandatory probes, existing
Docker-host2GiB/4GiB readiness and the existing pinned image/resource policy.
Packet SHA256:
4303faf0f44351dbb39e22d09e1047a85a94903e89948a568735fe523a794430
Program SHA256:
85628d69fb45df5e2ed296d66bb12596f1df6ea6c853fd6c7e3497cddadd31b1
Profile SHA256:
d9c7e4e30abc31c9d427c99e83cc1952026daf0e158281a95d9c5a96fb251ae0

Candidate/report/acceptance identities remain those above. Any mismatch invalidates
the packet; do not regenerate or modify it under an execution approval. A future
separately approved one-use runner must validate the packet, runtime identities,
fresh probes and source snapshots before dispatch, never nest the backend workload
lock, never retry, stop on mandatory/runtime failure, preserve complete evidence,
expire authorization and verify final Docker inventory/staging/source integrity.
No candidate calls, Docker jobs/probes, source applications or live generations
have run during this milestone. Actual worker execution/security behavior remains
unverified for this profile until the separately authorized runtime stage.


## Final validation and remaining limits

Focused checks:60/60 passed. Full resource-gated offline regression suite:
**1101/1101 passed**, exit0,1555.699seconds; no skipped tests reported. Full log:
evaluations/runs/allocator_binding_regressions.log. New active test module is in
the explicit inventory; the historical copy remains excluded. Final result data:
evaluations/runs/allocator_binding_validation_result.json.

After the full run, exact packet/program/profile/source hashes and all protected
source snapshots matched; candidate bytes unchanged, isolated Git staging empty.
The disposable allocator pilot stayed clean, and the previously delivered Word
Counter change stayed intact. execute remains blocked and EXECUTION_ENABLED=False.
Zero candidate calls, live model requests, Docker jobs or fresh isolation probes.
No source application, default model change, Python subset expansion or Windows
settings change occurred. The existing10 reviewed dependency hashes remain exact.

This completes the authorized offline implementation only. Synthetic per-vector
passes test grading logic; they are not allocator functional results. The actual
observer's Docker runtime behavior, identity observations and functional outputs
have not been measured. Actual readiness/image/probe verification is deferred,
not assumed from static hashes or historical probe success. Runtime failure will
stop further candidate calls and preserve partial/unexecuted observations without
a full-suite score; mandatory verification failures block all credit and execution.

Request separate approval for exactlyONE Docker job containing at most24 calls
(two calls for each of the twelve fixed vectors), under the packet hash above,
with11 fresh mandatory probes before any candidate call, unchanged host readiness
and container restrictions, no retries or source changes. Source application remains
unavailable under that execution scope. No approval is recreated by this document.


## Approved Docker execution from ae7ab03: functional pass, later closure unresolved

ExactlyONE approved job ran,24 completed calls over12 fixed vectors, all passed.
All11 fresh mandatory probes passed before candidate dispatch. Candidate/manifest/
packet/program/profile/image bindings and before/after runtime verification passed.
Reported execution duration0.454s, exit0, no timeout, output truncation, incomplete
I/O or job stderr. Every vector's two calls matched expected values and unchanged
inputs, with distinct fresh exact dictionaries and allocation lists. No retry,
code alteration, model request or source application occurred.

| Fixed vector | Calls passed | Input/fresh dictionary/fresh list |
| --- | --- | --- |
| empty_zero | 2/2 | passed |
| empty_demand | 2/2 | passed |
| zero_demand | 2/2 | passed |
| partial_first | 2/2 | passed |
| ordered_partial | 2/2 | passed |
| exact | 2/2 | passed |
| excess | 2/2 | passed |
| zero_slots | 2/2 | passed |
| duplicates | 2/2 | passed |
| unsorted | 2/2 | passed |
| all_zero | 2/2 | passed |
| large | 2/2 | passed |

Complete per-call actual/expected values, input checks, raw frames, probe evidence,
inspection/identity/exit state and cleanup commands are preserved in
 evaluations/runs/allocator_functional_result.json. Consumed approval marker:
allocator_functional_consumed.json. The runner expired authorization, revoked its
cached probe report and verified default execution blocked, original source
snapshots unchanged and Git staging empty. Its final definitive Docker inventory
was VERIFIED EMPTY, and removal/absence of its container was verified.

Post-run readiness passed and60/60 focused offline regressions passed, log
allocator_functional_post_regressions.log. Full suite was not rerun;1101/1101 is the
prior offline-binding result, not a new execution-stage full run.

### Subsequent cleanup confirmation failure: do not hide or reinterpret
An extra read-only inventory check after those regressions failed its assertion
that readiness was true, inventory verified and all containers absent. We stopped
without retry or any further Docker/candidate operation. Current final inventory
is UNKNOWN; the prior runner's verified empty inventory remains valid historical
evidence but does not establish the later state. This does not prove an isolation
policy violation, and no specific timeout, wake-up delay or leftover container is
established by the available failure evidence.

The follow-up inspection script asserted BEFORE persisting its raw readiness
report. The process exited, so that raw report detail was lost. This is an operator
evidence-capture mistake, not a candidate failure, and cannot be reconstructed as
a passing cleanup check. Available traceback/condition and the evidence gap are
preserved in allocator_post_confirmation_failure.json, together with the earlier
successful native runner inventory and functional results. No complete-success
closure is claimed. Authorizations remain expired and execution disabled; current
staging is empty and source integrity was verified before the failed assertion.

Result SHA256: d823b3f5f4e31542ae814a54cc8296615fd8bd3db0105466128188cf85c12891

No source delivery is proposed while this final-cleanup confirmation remains
unresolved. A later explicitly reviewed read-only inventory confirmation should
reuse the runner's save-before-check pattern, preserve all raw evidence and never
rerun candidate calls/probes under the consumed approval. This evaluation supports
only a scaffold-assisted computational core on these fixed cases, not independent
whole-function implementation or general coding reliability.


## Fresh user-directed read-only confirmation: current inventory empty

Following the explicit next instruction, exactly one NEW read-only readiness/
inventory confirmation used the unchanged bounded procedure. The report was saved
BEFORE evaluating it. It definitively verified all containers absent; no container
was started, removed or altered, and no probe/candidate call was repeated.
Full raw report: evaluations/runs/allocator_inventory_confirmation_20261101.json;
exclusive claim: allocator_inventory_confirmation_20261101_claimed.json.
This establishes the CURRENT empty inventory. It does not explain the prior failed
assertion or recover its lost raw detail; that historical evidence gap remains.
No isolation requirement or timeout was relaxed and no automatic retry occurred.

Execution authorization remains expired, profile blocked by default, sources and
fixed evidence unchanged. No new tests were run for this read-only/documentation
stage;60/60 post-execution checks and1101/1101 prior offline full suite remain the
actual test results. Exact-byte reversible delivery is now prepared separately in
APPLICATION_REVIEW.md, pending explicit source-application approval.
