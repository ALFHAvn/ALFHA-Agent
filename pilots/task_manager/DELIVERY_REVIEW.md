# Task Manager feature delivery — awaiting safe tests

Prepared 2026-10-25. This is the concrete first deliverable for the practical
roadmap, not another model benchmark. The original pilot remains unchanged.

## Draft ready for review

The existing isolated Git workflow prepared a combined storage/test diff:

- `evaluations/runs/task_manager_delivery_diff.txt`
- `evaluations/runs/task_manager_delivery_review.json`

The implementation saves the updated list before returning success. Six new
acceptance tests cover persisted completion/data preservation, repetition,
case-sensitive/missing IDs, absent storage, invalid JSON and invalid storage
shape. All six original tests, imports, setup and module guard are preserved.
Both files parse and the strict baseline-preservation check passes. No candidate
program or test has executed; these tests have not passed functional validation.

This package uses already hand-authored reference text. It is not a successful
Qwen3 result or a repair of historical evidence. The last model proposal still
fails persistence. The hand-authored fallback makes a concrete reviewable feature
available while model reliability remains a separate unresolved limitation.

| Candidate file | SHA256 |
| --- | --- |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |
| test_storage.py | 4cdfbc07918b18a9ee66dceb4bb3d37a18d82b127e137f7fb0989717b2ce010c |

Main/README and original source bytes are unchanged. Temporary staging was
discarded; the complete candidate bytes remain in the review JSON.

## Shortest proposed safe path: reviewed-source validation profile

The existing pure-function worker correctly rejects this module. Do not bypass
that check. Rather than building a generic helper-capability framework now,
propose a separate disabled-by-default profile for **only exact reviewed source
hashes**. This is an execution-policy exception and needs explicit approval before
implementation/integration. It is not approved by this document or a saved hash.

Proposed implementation scope for approval:

1. Reuse existing Docker transport, approved image, mandatory security probes,
   bounded output, timeouts, cleanup and inspection. Change none of those limits.
2. Hard-bind a Task Manager-specific entrypoint to exact reviewed storage/test
   hashes plus pinned unchanged baseline context. Reject all other source, path,
   profile or task inputs. No caller-supplied trusted-hash list, Docker flags or
   general module execution interface.
3. Serialize bytes over existing bounded stdin, create files only in owned
   container tmpfs with a fixed filename set, and expose no project mounts,
   credentials, Docker socket or host filesystem.
4. Retain host-side expected outcomes and independently grade structured storage
   observations. Generated-test success alone must not establish correctness.
   Candidate stdout/claims are not trusted grading records.
5. Keep the existing pure-function policy and dormant AST prototype untouched.
   This is reviewed-source execution for one task, not arbitrary untrusted Python.
   Hash matching establishes identity, not safety; approval requires inspecting
   the exact bytes and verifying the fixed bootstrap and output protocol.
6. Develop with mocks/static fixtures only. Add fail-closed tests for changed
   bytes, stale grants, wrong paths, malformed observations, timeouts and cleanup.
   Broader regression checks belong at this integration point.
7. Keep candidate execution disabled. After implementation/security review,
   present exact jobs, vectors and hashes for a **separate execution approval**.
   Any changed draft needs fresh review, hashes and authorization.

No such runner or policy exception is implemented here. Do not call the low-level
transport as a workaround. The earlier capability design remains historical
research, not the immediate work item. No general helper namespace is introduced.

## Completion boundary

Finish by running only separately approved isolated checks, diagnosing actual
failures and presenting the tested diff and remaining risks. Still do not apply
it to the original project. Source application requires its own reviewed mechanism
and approval. Do not claim end-to-end autonomous model success for a hand-authored
fallback or claim functional success before tests actually execute.

## Actual checks in this preparation

37/37 focused ALFHA review-workflow regressions passed in 35.295 seconds under
resource readiness and serialized workload checks. They cover disposable staging,
readonly rejection, baseline preservation and review diagnostics. They are not the
six new Task Manager acceptance tests: those remain unexecuted. Full suite not run.
Source/fixture identity, candidate hashes and cleanup were checked; no local model
request, Docker job or candidate execution occurred. Runtime authorization remains
absent. Evidence: `evaluations/runs/task_manager_delivery_regressions.log` and the
corresponding readiness JSON.
