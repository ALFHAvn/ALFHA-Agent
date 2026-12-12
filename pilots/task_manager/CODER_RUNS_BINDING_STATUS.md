# Encoder binding: offline implementation complete

Subsequent separately approved native execution passed: 1/1 job, 6/6 vectors,
12 calls and all freshness checks, following 11/11 fresh probes. Authorization
expired; execute remains blocked. See CODER_RUNS_FUNCTIONAL_RESULTS.md for evidence.

Implemented after separate offline-only approval of CODER_RUNS_VALIDATION_REVIEW.md
at 0b10110. No model request, candidate execution or native Docker probe ran.

## Exact boundary

New host module: evaluations/runs_profile.py. New container-only observer text:
evaluations/runs_freshness_worker.py. Profile: reviewed-coder-encode-runs-v1.

Only the reviewed runs.py module hash
`e430f1044f25717693cce26eb361200ff7f7a998c6cd642927013654d0de52d8`
and its exact function substring hash
`96e79631bd376ce61f41dc00a62ddb28a8f6ad9fc8f889ff2f556d142e85d19e`
are accepted. The whole module is retained/verified on the host. Only the exact
unchanged function is included in the container request. FORMAT_VERSION and module
code are not executed. Unknown/missing/extra source, altered inputs or job fields,
different hashes, changed program/profile and execution_authorized=true fail closed.
The native execute entrypoint always returns blocked; job data grants no authority.

The existing pure AST validator, safe builtin set and bounded serializer are reused
without extending allowed syntax/methods. Whole-module rejection and general worker
registration remain unchanged. Original functional worker, harness, policy, six
vectors, expected outputs, Docker controls and source fixtures are untouched.
Stable sorted literals make frozen programs reproducible across processes.

The new trusted observer calls the same function twice with the same input object
per vector, with a fresh namespace per vector. It snapshots the first value before
the second call, both inputs, and both results afterward. Pure type/identity checks
measure exact list/pair/count types, outer identity, unique pairs within results
and disjoint pairs across results. These helpers accept values, never candidate
source or callables; their unit tests use ordinary trusted list objects.

Expected values stay host-only. Strict host grading independently checks both
outputs, first-result stability, unchanged inputs, exact value types and all
identity observations. Candidate claims/printed grades are not trusted. Protocol,
runtime, functional-assertion and transport/isolation failures remain distinct.
Missing output cannot pass or be counted as executed vectors. Runtime observations
record calls attempted, which may include a throwing call; a passing job requires
all twelve calls to return normally.

Hash matching and AST checks establish reviewed scope, not a general Python sandbox.
No filesystem, network, process, import, Docker or resource permission is broadened.
Actual isolation still depends on the existing verified Docker backend and fresh
runtime checks; the new container observer has not yet been executed in this stage.

## Actual tests and preservation

Final focused run: **123/123 trusted/mock regression tests passed**, including
14 new encoder-binding tests. Existing functional worker/evaluation, storage,
Coder storage, Docker transport and execution-backend checks were included.
This is not a full-suite result or a native integration/security claim.

Positive synthetic result grading and actual identity checks on trusted lists
passed. Negative tests cover wrong values/types/counts, modified input, reused outer
or pair lists, first-result mutation, missing identity/call evidence, forged/partial/
duplicate/extra output, source/vector/job/profile drift, policy rejection, missing
isolation, timeout/output/cleanup/inspection failures and blocked native execution.
The assembled program parses as Python; no candidate or worker source was imported
or executed. All five protected sources match, temporary staging is empty and
Qwen3 remains the default. Evidence under evaluations/runs/: runs_binding_tests.log,
runs_binding_test_status.json and runs_binding_readiness.json.

## Separate execution approval proposed

Frozen packet: evaluations/runs/runs_coder_execution_review.json.
Packet SHA256:
`364991b7404d8fc425ddb79a4aecef2696fb1d85d4caa3c00c72d7187144d381`.
Profile SHA256:
`a7694272442abbccc45c728d3ab9db2628ccdfcb5a6cd67d6ee02e4054dfea99`.
Program SHA256:
`e843c4a2bd868b4d56bb6273730b85edf365bcd327e47c39dabf699b805855b6`
(13,295 UTF-8 bytes).

Exactly **one Docker job, six original vectors, twelve calls**, no retry. Inputs:
[], [5], [1,1,2,2,2,1], [0,-1,-1,0,0], [2,2,2], [1,2,3]. Each is called twice,
not replaced by twelve new cases. Measure the original output, input preservation
and freshness requirements. No tests, CLI, full module, other candidate, source
application or live generation is included.

Require fresh Docker host readiness (2 GiB RAM/4 GiB commit), exact packet/source/
program/acceptance/image identities, definitive empty container inventory and all
eleven fresh mandatory probes. Preserve existing network-none, non-root, read-only,
capability/seccomp controls, CPU1/memory256 MiB/PID16, wall2 s, tmpfs1 MiB and output
64 KiB limits. Native transport owns workload exclusion, with no nested outer lock.
Verify runtime identity before/after, stop on mandatory failure, preserve complete
raw evidence and expire authorization after completion/abort. Confirm containers
and staging empty, sources unchanged and default execute blocked afterward.

Execution is **not authorized yet**. A later pass establishes only this exact
function under six fixed inputs and repeated-call observations, not module behavior,
general coding reliability, performance on large data or readiness to change defaults.
