# Storage draft: existing worker is not compatible

Read-only/non-executing assessment completed 2026-10-25. No Docker job, model
generation, candidate execution, image download or system change occurred.
Execution authorization was neither requested nor created.

Assessed the exact hand-authored draft retained in
`evaluations/runs/task_manager_manual_draft_result.json`, storage SHA256
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
Original source and model candidates were not changed.

## Confirmed blockers

The supported interface is a fixed-profile pure-function evaluator, not a general
Python project runner. `functional_harness.make_request` resolves registered task
profiles and keeps expected outcomes on the host. `task_manager_completion` is
not registered; request preparation rejects it with
`Unknown preserved-candidate task ID` before producing a worker request.

Separately, the actual non-executing `functional_validation.validate_source`
rejects the entire storage draft under the diagnostic completion signature:

- Contract expects one function and optional module docstring, not imports and
  multiple helper functions.
- Imports, raises, try/with constructs and filesystem-related attributes/calls
  are outside the current subset.
- JSON/Path/tempfile/os operations and load_tasks/save_tasks calls are unsupported.

The synthetic signature used for this static diagnosis is not a registered task
or permission to execute it. Full module parsing succeeds, but contract and policy
acceptance fail. A second deterministic test confirms that even the isolated
completion function is rejected for its helper calls. No extracted code executes.

The worker repeats policy validation inside the container and supplies only
approved pure builtins to fresh candidate namespaces. It provides neither the
storage helpers nor arbitrary modules. Existing kernel/container isolation is
necessary but does not make this unsupported worker contract suitable for storage
testing. Docker availability was not queried and current runtime isolation was
not reverified: neither is needed to establish these offline blockers.

## Do not substitute a different problem

Replacing load/save with in-memory mocks or extracting only mutation logic would
not check JSON persistence, missing files, invalid bytes or atomic-write behavior.
Such results cannot be reported as functional validation of this exact module.
Do not expand the global AST allowlist, enable imports, mount the project or
bypass worker/profile validation to make the draft run.

## Next safe design scope

If storage validation is pursued, prepare a separate design for a fixed,
storage-specific trusted harness and submit it for security review before any
policy/backend implementation. The design would need container-only temporary
JSON fixtures, unchanged no-network/non-root/resource/timeout restrictions, no
host mounts, trusted host expectations, bounded result schemas, input/output and
path containment, cleanup, and adversarial tests of grading integrity. Generated
tests cannot be trusted graders. Do not assume that these requirements are already
implemented or verified; container metadata alone is not execution evidence.

No such execution extension is implemented or authorized here. Existing review-only
drafting remains useful, but this candidate's functional behavior stays untested.
Separate generation, candidate execution and source-application approvals remain.

## Actual validation

42/42 focused host-side policy/protocol and Task Manager preparation regressions
passed, including two new tests for unsupported storage modules/helper calls and
rejection of an unregistered task. They use AST parsing and mocked worker results;
they do not execute candidate programs. Full suite not run. Production policy,
worker, task profiles, image and container restrictions are unchanged.

Evidence:

- `evaluations/runs/task_manager_worker_compatibility.json`: exact candidate hash,
  actual static diagnostics and request-rejection reason.
- `evaluations/runs/task_manager_worker_compatibility_tests.log`: executed tests.
- `evaluations/runs/task_manager_worker_compatibility_readiness.json`: resource
  observations before regression work, not execution authorization.
