# Encoder functional binding — offline approval required

Historical approval request: offline implementation was subsequently approved.
See CODER_RUNS_BINDING_STATUS.md for tested implementation and pending execution scope.

The preserved Coder 3B function passed static review; functional correctness is
unmeasured. This document proposes the smallest validation binding and observation
change needed by the original contract. No binding or execution is authorized here.

## Exact reviewed source and extraction

| Retained source | SHA256 |
| --- | --- |
| Complete runs.py | e430f1044f25717693cce26eb361200ff7f7a998c6cd642927013654d0de52d8 |
| Exact encode_runs function | 96e79631bd376ce61f41dc00a62ddb28a8f6ad9fc8f889ff2f556d142e85d19e |

Snapshots: evaluations/runs/runs_coder_module.py.txt and runs_coder_function.py.txt.
The second is the unchanged substring for candidate lines4–19, excluding the final
module newline. Reverify both actual hashes and the exact substring before building
any job. Do not reconstruct source from a diff or AST unparse it. Static name
inspection found no dependency on FORMAT_VERSION or any module global.

The current pure-function policy correctly rejects the whole module's constant.
Only the exact function substring is proposed for execution; no module permission
expansion, code rewriting, imports or broader Python methods are proposed. Its
shape passes the existing pure AST policy, which is not execution authorization
or proof of runtime safety. Preserve the full module for review even though it
will not execute. The current Task Manager storage profile is not applicable.

## Fixed inputs and scope

Reuse the six vectors and every extra observation already recorded in
evaluations/coding_context_acceptance.json, SHA256
`7eb628c77d24a0f30b6ea954e7ce524050ceae670856539d065aedfc3991497c`:
empty, singleton, separated repeated runs, zero/negative values, one repeated run,
and all-distinct values. No new inputs or expected answers.

**One proposed Docker job, six vectors, twelve function calls.** For each vector,
initialize a fresh candidate namespace, then call its function twice using the
same input object in that namespace. This explicit repetition measures the already
required cross-call freshness. It is not twelve different test vectors. The
current generic worker resets namespace per vector and cannot alone establish
this identity requirement; do not claim it does.

Trusted observation code, outside candidate globals, must record:

1. First result serialized before the second call and input immediately after it.
2. Second result, input after the second call, and first result serialized again.
3. Exact outer/pair list types, pair length two and positive exact-int counts.
4. Both outer results distinct from input and from each other.
5. Pair identities unique within each result and disjoint across results.

Host grading must independently compare both results and the retained first
snapshot against the original expected result; compare both input observations
against the original input; and require every type/identity observation. Expected
answers and grades must not enter candidate globals or job inputs. Strictly
validate observation schemas, indices, booleans, identities and bounded output.
Missing/partial/duplicate/extra output, errors or unavailable evidence cannot pass.
Candidate strings, stdout and claimed grades remain untrusted.

## Proposed offline implementation

After explicit offline-only approval, add a separate exact-hash encoder binding
and the minimal trusted observation driver. Reuse existing pure-source validation,
safe builtins, bounded result serialization, independent host transport/evidence
checks and Docker backend. No generic execution framework or broad task registry.
Keep the original functional worker/harness behavior and existing task fixtures
unchanged. A shared pure helper may be reused only without changing old behavior.

Pin the full module/function, six input vectors/acceptance, worker/program/profile
and approved image. Reject unknown source, jobs, vectors, keys or altered inputs.
The candidate cannot choose Docker options, imports, filesystem, network or process
permissions. Preserve all current non-root, network-none, read-only, capabilities,
seccomp, CPU/memory/PID/time/output limits and cleanup. Native execute stays
disabled by default; building a job or loading saved evidence cannot grant access.

Develop only with mocks and trusted fixtures. Test positive synthetic observations
and negatives for wrong values/types/counts, input changes, reused outer/pair lists,
first-result mutation on the second call, missing identity evidence, source/vector
drift, malformed output, timeout/cleanup/policy evidence and denied native execution.
Do not import, run or evaluate the preserved candidate during implementation.

This is a new reviewed-source execution binding and requires approval before
implementation/integration under the standing policy boundary. It is not covered
by expired generation authorization. Later execution requires a second approval,
after tested implementation and a frozen complete job/program review.

## Later execution conditions

Only after separate execution approval: fresh Docker 2 GiB RAM/4 GiB commit screen,
verified pinned image and empty mandatory inventory, all eleven fresh isolation
probes, exact source/vector/profile identity and runtime verification. One job,
twelve calls, no retries. Stop immediately on mandatory failure. Native transport
owns workload exclusion; no nested outer guard. Expire authority after completion
or abort, preserve complete evidence and confirm empty inventory/staging and
unchanged originals. Never execute the candidate on Windows or apply source edits.

## Actual preparation evidence

Review-only packet: evaluations/runs/runs_coder_validation_review.json, SHA256
`f780806afcc8deb959f6c49b2dd9c9d85c214e19e9d844b317d2eac6bbfb8b56`.
It contains exact sources, original six vectors, proposed observation/grading scope
and disabled authorization flags. No executable job has been built.

Lightweight checks confirmed original report/snapshots, exact function extraction,
absence of module dependencies, acceptance identity, module rejection and function
policy shape. All five protected sources matched; staging was empty. No policy,
worker, runtime code or original source changed. No generation, candidate execution,
Docker probe or fresh native security claim. Regressions were not rerun for this
data/documentation-only review; the preceding 37/37 result remains historical.
