# Documentation index

Start with the [Windows setup and quickstart](../README.md#start-here).
For release progress and priorities, use the
[development roadmap](../DEVELOPMENT_ROADMAP.md).

## Current coding workflow

| Need | Read |
| --- | --- |
| Preview a whole function or an explicitly selected statement/body range | [Coding review](usage/CODING_REVIEW.md) |
| Use the earlier interactive review flow | [Interactive review](usage/INTERACTIVE_REVIEW.md) |
| Map requirements to authorized files before generation | [Offline coding plan](usage/CODING_PLAN.md) |
| Understand static review and generated-test contracts | [Review acceptance](usage/REVIEW_ACCEPTANCE.md) |
| Record a review judgment without applying changes | [Audit-only decisions](usage/REVIEW_AUDIT.md) |

Previewing, parsing and accepting a diff for review do not establish behavioral
correctness. Live model requests, candidate execution and source application need
their own authorization; historical commands and saved approvals do not grant it.

## Architecture and boundaries

- [Isolated Git checkpoints](architecture/GIT_CHECKPOINTS.md) and
  [coordinated multi-file staging](architecture/MULTI_FILE_TASKS.md).
- [Integrated coding workflow](architecture/CODING_WORKFLOW.md) and
  [structured model-to-tool reliability](architecture/MODEL_TOOL_RELIABILITY.md).
- [Function-focused coding presentation](architecture/CODING_PRESENTATION.md).
- [Selected-region design](architecture/SELECTED_REGIONS_DESIGN.md),
  [region review](architecture/REGION_REVIEW.md), [request coordination](architecture/REGION_COORDINATOR.md),
  [handoff](architecture/REGION_HANDOFF.md) and [transport](architecture/REGION_TRANSPORT.md).
- [Live boundary](architecture/REGION_LIVE_BOUNDARY.md),
  [one-request generation](architecture/REGION_GENERATION.md) and
  [generation approval design](architecture/REGION_GENERATION_APPROVAL.md).
- [Human-acceptance/source-application design](architecture/HUMAN_ACCEPTANCE_DESIGN.md).

These explain components and their development stages. The current source and
fresh verification govern an actual operation; a design document is not proof
that a capability is implemented or authorized.

## Functional validation and measured results

The [pilot index](../pilots/README.md) summarizes delivered, assisted, and
incomplete outcomes.

For walkthroughs, see the [time-report review pilot](pilots/REVIEW_PILOT.md),
the [Task Manager workflow pilot](pilots/TASK_MANAGER_PILOT.md), and the
[editable-scope example](pilots/SCOPE_EXAMPLE.md).

- [Restock pack-size checkpoint](../pilots/restock/PACK_SIZE_CHECKPOINT_REVIEW.md#approved-checkpoint-completed).
- [Time-window coverage checkpoint](../pilots/coverage_summary/GIT_CHECKPOINT_REVIEW.md#approved-checkpoint-completed).
- [Two-file utilization checkpoint](../pilots/coverage_utilization/GIT_CHECKPOINT_REVIEW.md#approved-checkpoint-completed).
- [Deadline follow-up and incomplete result](../pilots/deadline_summary/ELIGIBILITY_REVIEW.md#approved-follow-up-result).
- [Docker transport](../evaluations/DOCKER_TRANSPORT.md),
  [bounded Docker readiness](../evaluations/DOCKER_READINESS.md) and
  [functional worker](../evaluations/FUNCTIONAL_WORKER.md).
- [Task Manager pilot](../pilots/task_manager/README.md).
- [Qwen3 pending-list functional results](../pilots/task_manager/FOCUSED_FUNCTIONAL_RESULTS.md).
- [Coder persistence functional results](../pilots/task_manager/CODER_FUNCTIONAL_RESULTS.md).
- [Coder unfamiliar-function functional results](../pilots/task_manager/CODER_RUNS_FUNCTIONAL_RESULTS.md).
- [Assisted search functional results](../pilots/task_manager/SEARCH_FUNCTIONAL_RESULTS.md)
  and its [exact-hash binding](../pilots/task_manager/SEARCH_BINDING_STATUS.md).

Results are bounded to the named candidates and fixed cases. Keep independent
model completion distinct from feedback-assisted or manually repaired delivery.
The search result includes a manual repair. Candidate execution remains disabled
by default; none of these links grants a new execution attempt.

## Historical investigations

- Development history (local archive).
- Generation latency (local archive) and
  coding presentation results (local archive).
- Focused pending-list comparison (local archive).
- Resource feasibility (local archive),
  Qwen3 residency (local archive),
  readiness policy review (local archive) and
  earlier pagefile review (local archive).
- [Evaluation history](../evaluations/README.md): opens with the early Step 25/26
  system and commands, not a current quickstart. Do not run historical benchmarks
  as part of ordinary setup.
- [Earlier storage audit](../evaluations/STORAGE_AUDIT.md): measurements and cache
  candidates are historical; they are not current cleanup authorization.

## Repository organization and evidence

Read [repository layout and retention](REPOSITORY_LAYOUT.md) before proposing file
moves, dependency rebuilds or cleanup. Most local storage is ignored evidence,
not Git history. Ignored artifacts are not backed up by a Git push and are not
automatically disposable. Some retained reports are in temporary directories;
preserve referenced artifacts rather than assuming all temporary paths are safe
to remove.
