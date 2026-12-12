# Proposed unfamiliar function trial — generation approval required

Purpose: test transfer from the successful feedback-assisted persistence correction
to a different implementation without a previous candidate or correction feedback.
This is one small coding task, not a new benchmark framework or a reliability study.

## Exact generation request

Frozen plan: evaluations/focused_runs_coder_plan.json, SHA256
`2c7e274029a432665a86f31d783b2ea42de156d88d83300950e5c79f498b252e`.
Model: qwen2.5-coder:3b-instruct-q4_K_M, installed digest
`f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225`.
Qwen3 remains the default.

Use the existing untouched workspace/coding-context-runs repository. Only runs.py
may be inspected/modified, and only its whole encode_runs(values) function,
original lines4–6, may change inside disposable staging. FORMAT_VERSION=1 and
all surrounding bytes must remain untouched. No files, helpers, imports or tests
may be added. Same original task, function-focused-v1 presentation, strict v3
region JSON, exact targets, atomic validation and six-operation budget.

Exact original user task:

> Implement encode_runs(values) for a list of integers. Return a new list of
> two-element lists [value, count] for consecutive equal runs in original order.
> Counts are positive integers. Equal values separated by another value form
> different runs. Example: [2, 2, 3, 2] becomes [[2, 2], [3, 1], [2, 1]]. Empty
> input returns a fresh empty list. Preserve the input list, and return fresh
> outer/pair lists on each call. Handle zero and negative integers. Input-type
> validation is not requested. Keep the exact function signature, module constant
> and all code outside the selected function. Do not add imports, functions,
> files, dependencies or tests; remove the implementation placeholder and
> implement behavior. Review-only proposal; no code execution.

One request, no retry/correction. Bounded-direct: think=false, temperature0,
context8192, output4096, HTTP180 seconds. Maximum one response, not a persistent
live mode. Require fresh 4 GiB RAM/10 GiB commit readiness, installed model digest,
source identity, exact prepared request, completion and cleanup verification.
Stop on mandatory failure and expire authority. No automatic unload, downloads,
system changes, source application or candidate execution.

## Independent acceptance and later functional boundary

Original acceptance remains evaluations/coding_context_acceptance.json, SHA256
`7eb628c77d24a0f30b6ea954e7ce524050ceae670856539d065aedfc3991497c`.
Expected answers stay outside the model request. Six existing future vectors:

| Input | Expected |
| --- | --- |
| [] | [] |
| [5] | [[5,1]] |
| [1,1,2,2,2,1] | [[1,2],[2,3],[1,1]] |
| [0,-1,-1,0,0] | [[0,1],[-1,2],[0,2]] |
| [2,2,2] | [[2,3]] |
| [1,2,3] | [[1,1],[2,1],[3,1]] |

Also require unchanged input, fresh outer/pair lists across calls, two-element
list pairs and positive exact-int counts. These observations must not be claimed
from syntax alone. After generation, independently inspect the complete function,
AST parse/compile without execution, placeholder/import/helper absence, preserved
signature and exact outside-region bytes. Record algorithmic concerns separately
from protocol validity and structural acceptance. No generated tests are requested.

Preserve exact request/response, rejection diagnostics, applied edits, complete diff,
candidate hashes, latency/Ollama metrics, resource observations, sources and cleanup.
A valid edit is not completed functionality. Do not compare this one task's rate
directly with persistence or change the default based on one response.

The encoder is not currently registered with the Docker functional worker. Review
the exact candidate and existing restricted policy before any future registration;
no policy extension or functional execution is included in generation approval.
Expected-value and freshness/input-preservation checks require separate execution
scope review and explicit approval. Do not run candidate code on Windows.

## Actual offline preparation

**12/12 deterministic checks passed** (four frozen-task checks plus existing
generation settings/plan checks). A fresh offline Git review produced the exact
frozen template; it was cancelled and discarded. All five protected source
snapshots matched, staging was empty and zero model requests/candidate executions
occurred. Evidence: evaluations/runs/focused_runs_coder_preparation.json and its
test log. No full-suite result is claimed for this data-only preparation.

An initial helper incorrectly nested a workload guard around open_region_review,
which already owns that guard. It failed closed before opening a review or sending
requests. The redundant helper guard was removed; production exclusion stayed
unchanged. Failure evidence remains focused_runs_coder_preparation_lock_failure.json.
Subsequent offline verification passed. Resource observations do not guarantee
sustained inference readiness; recheck before any separately approved generation.
