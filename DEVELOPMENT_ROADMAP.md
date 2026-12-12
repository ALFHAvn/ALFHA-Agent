# ALFHA development roadmap

ALFHA’s first release is a local, human-reviewed coding assistant for scoped
Python changes on Windows. The longer-term goal is to handle more of the
software lifecycle through one orchestrator and specialized tools.

## Current status

| Capability | Evidence |
| --- | --- |
| Reproducible setup | A fresh Windows x64 CPython 3.12 environment installed the pinned dependencies, completed an offline preview, and passed 58 focused checks. |
| Task preparation and review | An owner can select functions by name. Coding review checks the Git commit and authorized file hashes, then uses isolated staging to retain a diff and diagnostics. |
| Functional validation and delivery | The restock pack-size and time-window pilots passed 14/14 and 8/8 fixed cases. The two-file utilization change passed 8/8 plus a precision case after a reviewer-guided correction. Each reached a clean local pilot checkpoint. |
| Requirement completeness | The deadline pilot remained incomplete after three proposals. The final correction excluded completed tasks but lost safe handling of missing dates. Targeted review warnings now surface that regression and the earlier precision pattern. |

[Setup and usage](README.md#start-here) · [Pack-size results](pilots/restock/PACK_SIZE_REVIEW.md#pack-size-candidate-functional-result) · [Coverage results](pilots/coverage_summary/REVIEW.md#approved-functional-result) · [Utilization checkpoint](pilots/coverage_utilization/GIT_CHECKPOINT_REVIEW.md#approved-checkpoint-completed) · [Deadline findings](pilots/deadline_summary/ELIGIBILITY_REVIEW.md#approved-follow-up-result)

## First-release priorities

1. Measure first-pass functional success on a small set of unfamiliar Python
   changes. Fix independent acceptance cases before generation and record
   first-pass, reviewer-guided and assisted outcomes separately.
2. Use actual failures to improve task presentation and review. The deadline
   trial is closed. Keep its saved responses and cases available as regression
   evidence.
3. Run the full regression suite at the release integration point. The latest
   review improvement at `e780a8b` passed 105 focused checks.
4. Keep the Windows quickstart, supported task shapes, and review steps easy
   to find in the [documentation index](docs/README.md).

## Workflow boundaries

Qwen3 4B through local Ollama is the default. One-use generation, Docker
execution and source delivery require separate approval. Preserve explicit
file and region permissions, atomic staging validation, the six-operation
ceiling, the 180-second generation timeout and serialized workloads.

Generation readiness requires 4 GiB available RAM and 10 GiB commit headroom.
Docker and regression workloads require 2 GiB and 4 GiB. Candidate execution
uses the pinned Docker image, all eleven fresh probes, and strict runtime
verification and cleanup. The historical runtime verification anomaly remains
unexplained. See the [Docker transport](evaluations/DOCKER_TRANSPORT.md) and
[repository layout and retention](docs/REPOSITORY_LAYOUT.md).

## Later capability goals

Grow from repeatable scoped changes to larger edits, more languages, persistent
project context, debugging, and deployment and maintenance workflows. Keep one
orchestrator until a concrete task warrants specialized agents.

## Historical record

The development history (local archive) retains earlier decisions,
failed attempts and superseded priorities, including the
complete previous roadmap (local archive).
The individual pilot reviews retain their own evidence and acceptance criteria.
