# Replenishment candidate: proposed exact-hash functional binding

Read-only design review, 2026-11-04. No execution profile has been implemented or
enabled; no candidate, Docker job or probe ran during this review. Approval below
is for OFFLINE implementation/testing only; execution would need another approval.

## Immutable candidate and acceptance

Candidate restock.py SHA256:
`1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112`.
Saved native report SHA256:
`0f7adad9200cf3aebb5bd8b7edf2722d0a37dca2015884332ca7cb279bc68527`.
Independent [acceptance.json](acceptance.json) SHA256:
`5ca85af77773dce48d9d76170f7f419b2bfbc2494d971fee9abf835cfa26eff6`.
Source snapshot remains a stub: it is not replaced by preparing this profile.
Only the preserved restock.py text, plan_restock(items), and these eight frozen
vectors would be accepted. README, other candidates and arbitrary functions are
outside execution scope. No source, expected-answer or AST-subset changes.

| Fixed vector | Expected total units | Expected cost_cents |
| --- | ---: | ---: |
| empty | 0 | 0 |
| sufficient | 0 | 0 |
| exact | 0 | 0 |
| one | 3 | 51 |
| mixed | 5 | 43 |
| duplicate_sku | 3 | 19 |
| zero_cost | 3 | 0 |
| zero_target | 1 | 6 |

Complete expected dictionaries/order/strings are in the pinned acceptance file;
these totals alone are not a substitute. No vectors have been executed.

## Concrete gap in current worker

functional_worker.py (SHA256
`cc373e1798f44595be832b71abf9d76c672fea1c7ea64838c0b1f95b65ef9724`)
serializes value and args_after. Its new_list flag checks only a top-level list.
This candidate returns a dictionary containing a list/dictionaries. Serialization
loses object identity, so current output equality/unchanged-input grading cannot
establish freshness. Do not repurpose new_list to mean something different or
mark freshness passed because values look correct.

## Smallest proposed implementation

Reuse the exact-profile approach in evaluations/order_quote_profile.py, unchanged
Docker transport, AST policy, generic functional worker and host stream parser.
Do not edit those generic files or historical profile pins.

A new disabled-by-default exact-candidate profile would derive a bounded program
from the pinned existing worker. At exactly validated call/serialization boundaries,
trusted observation code would retain references to input list/dict containers
(including nested metadata) BEFORE the candidate call. Afterward it would verify:

- Result is a dict with exactly shortages/total_units/cost_cents; shortages is a list.
- Result root, shortages list and each shortage dict are distinct from every retained
  input container and from other output containers.
- Each result record has exactly sku/units; expected values/types are still graded
  independently on the host, not asserted by candidate-controlled code.

The worker would serialize a bounded observation envelope containing the candidate
result and exact Boolean freshness evidence. The envelope is constructed by trusted
worker code AFTER the candidate returns, outside its restricted namespace. Existing
new_list semantics stay untouched. Expected answers, grades and assertions stay on
the host. The original candidate bytes are never patched or wrapped into a changed
candidate source. No observer objects/helpers are passed to the function or added
to its globals. Unknown/missing/malformed freshness evidence must fail closed.

The host would reuse existing strict frame parsing, typed JSON comparison and
args_after preservation checks. Per-vector output must exactly match the original
expected result, freshness must be true, and nested inputs must be unchanged.
The generic worker/profile dependencies, observer text, candidate, vectors, job
program and pinned image must all be bound and verified. Ambiguous or changed
worker insertion boundaries must reject program construction. Profile execute()
remains blocked; building or loading a job cannot grant authority.

This is a proposal, not established security evidence. AST acceptance alone does
not establish runtime safety. Freshness means observed container identity during
each fixed call, not proof about untested inputs, temporary mutations or behavior
across arbitrary future invocations. The existing worker isolates each vector's
candidate namespace; within one authorized job it catches ordinary exceptions and
continues remaining vectors. A mandatory isolation/runtime verification failure
must still stop the batch immediately without a new job or retry.

## Offline verification required before any execution request

Use mocks/synthetic frames and trusted fixture text only. Cover exact positive
binding; changed source/hash/manifest; incomplete job; unauthorized file/function;
policy rejection; changed/ambiguous insertion boundaries; malformed/missing/false
freshness evidence; wrong typed values; changed nested inputs; duplicate/extra
stdout frames; runtime/timeout evidence; cleanup failure and policy mismatch.
Inspect generated worker text without importing/invoking it. Any controlled trusted
observer integration checks require their own scoped review if execution is needed.
Do not execute the preserved model candidate during offline development.

## Proposed later execution scope, NOT currently approved

After offline implementation/tests/review: one Docker job, eight fixed calls,
preceded by all11 fresh mandatory behavioral probes. Require fresh Docker host
readiness2GiB RAM/4GiB commit, pinned image and definitive empty final inventory.
Use existing image python@sha256:2ed6491b93cd49272ee6de2b5a38440c3448360322c089fc23e370722d74179d.
Unchanged network-none, non-root, read-only root, cap-dropALL, NNP/seccomp, CPU1,
RAM256MiB, PID16, controlled tmpfs1MiB, output64KiB and wall2s; no host mounts/socket.
No generated code on Windows, source application, retries or persistent execution.
Authorization must expire on completion/abort. Complete raw verification, per-vector
observations, grading results, cleanup and source integrity must be retained.

## Decision requested now

Approve only the offline exact-hash profile and trusted observation implementation
above, with mocked/static tests. No execution identity is enabled by default and no
candidate execution is authorized. Existing88/88 focused post-generation checks
remain the latest result; no new test run was needed for this read-only design.

## Offline implementation completed: 2026-11-04

The separately approved implementation is complete. New
[evaluations/restock_profile.py](../../evaluations/restock_profile.py) binds only
restock.py SHA2561483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112,
plan_restock(items), the unchanged eight-case acceptance manifest, pinned image,
reviewed dependencies and exact generated program. make_job/validate_job are data
operations; EXECUTION_ENABLED=False and execute() always blocks, including when
passed approved=True. The generic task registry does not register this task.

[evaluations/restock_observer.py](../../evaluations/restock_observer.py) is trusted
ordinary Python, not candidate code. Tests invoke it on hand-built containers only.
Its functions are copied into the generated Docker program outside candidate
globals. Before invocation, it retains all original input list/dict references,
including nested metadata, with size/depth bounds. After invocation, the envelope
contains the unmodified returned object and freshness evidence: root, shortages
list and each two-key output record must be distinct from all original containers
and from each other. Removing original input references cannot defeat the retained
identity set. Malformed output shape yields false evidence, not a repaired result.

Host grading reuses strict generic frames and typed JSON/input-preservation checks.
It additionally requires an exact result/fresh envelope and an actual bool flag;
missing/extra/incorrectly typed evidence is a protocol failure. False freshness is
a failed assertion even if all values match. Per-vector reports expose original
actual/expected values plus result_fresh/result_identity_valid. Expectations and
grading decisions are never sent to the worker. Existing new_list semantics are
unchanged. The profile only inserts trusted observations at three exact pinned
boundaries; missing/ambiguous boundaries reject program creation. Deterministic
bootstrap normalization follows the existing order-quote profile.

No generic worker, validator, Docker transport, execution policy, historical
profile or candidate bytes changed. Regression discovery now includes the new
module explicitly. This new profile is an exact approved identity binding, not a
relaxation of the allowed Python subset or Docker permissions.

Actual verification: **86/86 focused tests passed in2.859s**, no failures/errors/
skips. Modules: restock profile/observer, historical order-quote compatibility,
functional worker protocol, execution backend, Docker transport and active test
inventory. Coverage includes trusted fresh/aliased/nested/removed-reference objects,
shape/size/depth bounds, source/manifest/dependency/job tampering, rejected policy,
ambiguous bootstrap boundaries, hash-seed stability, missing/malformed/false identity,
wrong values/types/order, changed nested inputs, extra/malformed frames, runtime/
compilation errors, timeout/policy/inspection/cleanup failures and disabled execution.
Generated code was parsed/compiled without running it. No preserved candidate or
full worker was imported/invoked; no real Docker jobs/probes, live model or source
application occurred. No full-suite result is claimed. Resource readiness passed,
workloads were serialized, sources/protected projects remain unchanged and staging
is empty. Logs/results: evaluations/runs/restock_binding_*.

Frozen future execution packet: evaluations/runs/restock_execution_review.json,
SHA256 `769da27b889695f103b4f024d31940bb7042456c5c539926c2eea6790cda8b79`.
Profile hash: `494f8d647c1d939e9d08fb513176fa62580d326b1ce5150bd3c011cca90daa01`.
Program hash: `18fe261dbf54122724bfdf240c0393b08f50cd1ce55ef88fae386e73563d7ff9`
(15,805bytes). Packet authorization flags are false; it cannot recreate approval.

Remaining limitation: observer behavior is verified on trusted host fixtures and
synthetic worker frames, not yet in a real container. Current Docker/isolation
availability was not reverified in offline implementation. The new candidate's
functional result,8vectors, remains entirely unexecuted. No general security or
coding reliability claim follows from these tests. A future approved run must
perform all11 fresh mandatory probes, verify exact packet/program/source/policy,
use the unchanged Docker-host readiness2GiB/4GiB and container limits, then execute
at most ONE job/EIGHT calls with no retries. Any mandatory verification failure
aborts; retain evidence, expire authority and verify final inventory/cleanup/source
integrity. Request separate execution approval for that exact packet before running.

## Actual separately approved execution

The one approved job completed on2026-11-04: **8/8 fixed vectors passed**, including
trusted nested output freshness and unchanged input observations. All11 fresh
mandatory isolation probes and strict before/during/after runtime checks passed.
No recorded implementation/runtime/policy/infrastructure/security failure; no retry.
Authorization expired, defaults blocked, post-regression inventory/staging empty,
original sources unchanged.86/86 focused post checks passed; no full suite.
See [full functional outcome](FUNCTIONAL_RESULTS.md) for per-call results, identities,
raw evidence hashes and limits. Execution approval is consumed and cannot be replayed.
The earlier unexecuted/unknown statements describe preparation, not current status.
Next prepare source delivery review, requiring separate application approval.
