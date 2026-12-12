# Encoder: approved Docker functional results

One separately approved execution attempt used the frozen packet at ad8c012.
All eleven fresh mandatory probes passed before the single candidate job.
No retry, live generation, source application or Windows candidate execution ran.

## Actual per-vector results

| Input | Expected result on both calls | Calls | Grade |
| --- | --- | --- | --- |
| [] | [] | 2 | Passed |
| [5] | [[5,1]] | 2 | Passed |
| [1,1,2,2,2,1] | [[1,2],[2,3],[1,1]] | 2 | Passed |
| [0,-1,-1,0,0] | [[0,1],[-1,2],[0,2]] | 2 | Passed |
| [2,2,2] | [[2,3]] | 2 | Passed |
| [1,2,3] | [[1,1],[2,1],[3,1]] | 2 | Passed |

**1/1 job, 6/6 vectors passed, 12 calls observed.** All calls returned expected
values. Every vector also passed: unchanged input after each call; first-result
stability after the second call; exact list/pair/int types and positive counts;
outer results distinct from input and each other; pair identities unique within
and disjoint across results. Empty results contain no pairs; their outer-list
freshness was independently observed.

Host grading used actual values and trusted container observations, not candidate
pass flags or generated tests. No runtime errors, incomplete observations,
policy-verification differences or mandatory isolation failures were recorded.
Zero vectors were unexecuted. Unlike persistence, this candidate was produced
without a previous implementation or correction feedback. No authored repair
was inserted by the controller.

## Exact executed scope and evidence

Only encode_runs was executed, as the unchanged substring from candidate lines
4–19. The surrounding module and FORMAT_VERSION were not executed. Both hashes
were reverified before dispatch:

- Full runs.py: e430f1044f25717693cce26eb361200ff7f7a998c6cd642927013654d0de52d8.
- Function: 96e79631bd376ce61f41dc00a62ddb28a8f6ad9fc8f889ff2f556d142e85d19e.
- Frozen packet: evaluations/runs/runs_coder_execution_review.json,
  SHA256 364991b7404d8fc425ddb79a4aecef2696fb1d85d4caa3c00c72d7187144d381.
- Profile: a7694272442abbccc45c728d3ab9db2628ccdfcb5a6cd67d6ee02e4054dfea99.
- Program: e843c4a2bd868b4d56bb6273730b85edf365bcd327e47c39dabf699b805855b6.
- Complete native evidence: evaluations/runs/runs_coder_docker_result.json,
  SHA256 9dd86442435244b7325761cee1572ead24b62b69f26b30459fc8809f6f79786a.
- Compact per-vector record: evaluations/runs/runs_coder_docker_summary.json.

The full report preserves exact job/program, resource/readiness observations,
fresh probes, before/after runtime verification, inspection, stdout/stderr/exit
metadata, original native grades, transport audit, cleanup and source snapshots.
Grading used original typed in-process runtime evidence. Saved JSON was summarized,
not replayed as execution permission or converted into native verification data.

## Isolation and closure

All 11 fresh probes passed: calculation, timeout, network denial, host-file denial,
memory/CPU/process limits, read-only/non-root, output limit, unsafe configuration
rejection and cleanup. Approved pinned image, empty mandatory inventories,
candidate/acceptance/program identity and Docker host 2 GiB RAM/4 GiB commit
readiness passed. Existing container restrictions/limits remained unchanged.
Native transport owned workload exclusion; no nested outer lock or retry.

The job container was verified removed; final Docker inventory was definitively
empty. Temporary staging was empty, all five protected source snapshots matched,
one-use execution authorization expired and default execute remained blocked.
Default model, source permissions, original fixtures and security policy unchanged.

Post-run **123/123 focused trusted regressions passed** under readiness. Evidence:
runs_coder_docker_post_tests.log, runs_coder_docker_post_status.json and
runs_coder_docker_post_readiness.json under evaluations/runs/. This is not a full
regression-suite result. No additional candidate jobs were included in these tests.

## Practical implication and limits

Static completeness is now backed by real values, input preservation and identity
observations for this exact function under the six fixed inputs. Combined with
the earlier persistence correction, this supports using the explicit Coder option
for another human-reviewed coding task; it does not establish model superiority,
repeatable reliability or general software-engineering competence. Qwen3 stays
the default. Large inputs, performance scaling, input validation, module-level
behavior and arbitrary data are untested. The historical runtime-verification
anomaly remains unexplained; this passing run does not resolve its cause.

Next prioritize practical invocation of the existing opt-in Coder/function-focused
review workflow and a real authorized coding request, rather than another toy
benchmark or applying a change solely to claim delivery. Preserve source protections,
isolated staging and human approval for live requests, execution and application.
No new live or execution authority remains from this run.
