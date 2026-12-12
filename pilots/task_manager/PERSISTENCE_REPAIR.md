# One proposed minimal persistence repair

Preparation only. No generation or execution authorization is granted here.
The preceding whole-function attempt was valid JSON but again omitted saving.
This proposal narrows the coding action rather than repeating that request.

## Exact scope for separate approval

- One local qwen3:4b request, no retries or corrective generation.
- Source: `[local path redacted]`,
  a new disposable Git repository containing the exact retained failed candidate.
  Original candidate storage SHA256:
  `419bdefa7fe19c5ecbc42882302b13effdf42b254b5c16268174f59a8fb9d059`.
- **Only storage.py line 62**, the matched branch's `return True`, is a selected
  replacement region. The model must supply the minimal correctly indented
  persistence-before-success sequence while retaining the successful return.
  All surrounding code stays unchanged. main.py, test_storage.py and README.md
  are read-only. No test authoring, new files, imports or helper modifications.
- The exact user request is tracked in `persistence_repair_request.json`.
  The frozen payload, source hashes, schema and normalized template are saved in
  `evaluations/runs/task_manager_persistence_repair_preparation.json`.
- Existing region JSON schema and atomic validation; six-operation ceiling
  unchanged. Only one region exists, usable once. Unrecognized/duplicate region
  IDs or mixed unauthorized operations cannot stage any edits.
- Existing bounded-direct settings: think=false, num_predict=4096, num_ctx=8192,
  temperature=0, HTTP timeout=180 seconds. Existing system/scope-example text,
  model identity gate, source freshness and resource checks remain unchanged.
- Preserve exact response, duration/token/completion evidence, candidate snapshots
  and hashes, diagnostics and combined diff. No automatic repair or retries.
- **No code/test execution or application** to this source or the delivered pilot.
  Only isolated review staging may change. Candidate execution, if later needed,
  requires a new exact-code/policy review and separate approval; the approved
  hand-authored profile does not authorize this model candidate.

## Independent review criteria

1. Strict proposal is accepted for the one authorized region and AST parses.
2. All bytes outside the selected statement are preserved, as are other files.
3. Inspect that the updated list is saved before returning True, retaining exact
   ID matching, repeated completion, unknown fields and unrelated state/order.
4. Inspect that missing-ID paths still return False without saving and invalid
   storage/load/save errors propagate. Call-name observations are advisory only.
5. Preserve the result even if incomplete. Separate static criteria from untested
   runtime functionality; do not count valid JSON or a save-call name as proof.
6. Verify expired one-use authorization, unchanged sources and staging cleanup.

## Offline preparation checks

87/87 focused ALFHA tests passed under resource/workload checks. The added real-Git
test recreates the exact failed candidate, selects only line 62, stages a trusted
mock repair, checks exact before/after bytes and unchanged source, and confirms an
unauthorized test-file action atomically rejects the batch. It executes neither
candidate Python nor tests from that project. Existing review/plan/CLI checks
remain passing; no full suite was repeated for this request fixture/test addition.
Logs: `evaluations/runs/persistence_repair_regressions.log` and readiness evidence.

The disposable baseline is retained clean for possible approved generation;
temporary inspection staging is discarded. The original failed evidence, previous
follow-up repository and delivered hand-authored feature remain unchanged.
No Ollama generation or Docker job runs during preparation. Resource snapshots
do not prove future readiness: all mandatory checks must run again at dispatch.

## Actual approved request outcome — 2026-10-25

The user approved one live repair request at `d7c971f`. Frozen plan SHA256
`78bab21f3645a6c64820b1eddbb5f34367e71f7e3ffa74f292c11a9d6c4a2f1d`
and normalized template matched. Fresh memory/workload, Ollama API, exact model
digest, source snapshot/hash and tracked-fixture checks passed. Exactly one
request completed, with no retry or corrective request.

**Task failed requirement review.** The response was valid strict JSON, consumed
1/6 operations, changed only the selected statement and passed AST parsing, with
zero rejected actions. However, the replacement was:

```python
    task['completed'] = True
    return True
```

It omitted persistence again and used four spaces instead of the selected line's
twelve. In the surrounding function, these statements are outside the for loop
and ID condition. Static inspection therefore predicts that a nonempty list
always modifies its last task and returns True, including missing IDs; a match
earlier in the list can also affect the unrelated last task. An empty list would
reference an unbound task variable. The final return False is unreachable.
These are source/AST findings, **not observed runtime test results**.

The controller preserved exact selected-region semantics and did not silently
fix indentation. No bytes outside that region or in the three read-only files
changed. Valid JSON/AST and authorized text edits do not imply semantic safety.
The local model's reasoning cause is unknown; budget exhaustion, timeout,
truncation and edit-matching failures were not observed here.

Client response time was 6.672s; Ollama reported 6.541s total, 3.821s loading,
1.074s prompt processing (3,043 tokens), 1.619s generation (118 tokens), no
thinking content and done=true/reason=stop. No first-token measurement is available
for the nonstreaming interface. The response stayed below the cap. Timing differs
from the previous attempt partly in model loading; this is not evidence of
repeatable latency or correctness improvement from narrowing the region.

New candidate storage SHA256:
`309fa3ab57dbe1e0363abe5f41bafd1ac2242609dd2e29c84abd88e132edb878`.
Raw result SHA256:
`492941055047aa1314f32a6ba6328b0efe97b0b5a539e81bd3f6084ad257ba97`.
Full request/response and metrics:
`evaluations/runs/task_manager_persistence_repair_live_result.json`.
Independent scope/AST/source/cleanup evidence:
`task_manager_persistence_repair_assessment.json`; exact retained snapshots:
`task_manager_persistence_repair_saved_review.json`; diff:
`task_manager_persistence_repair.diff`. One-use marker and preview are preserved.

Authorization expired, default live generation/execution remain disabled, and
temporary staging is empty. Repair baseline and delivered hand-authored feature
are unchanged; the delivered pilot still has only its approved storage.py change.
No candidate code, tests or CLI executed and nothing was applied. No new regression
suite was run for this unchanged-controller live request/documentation; 87/87 is
the preceding preparation result. Original evidence is preserved without repair.

Next safe work: use this exact saved failure in deterministic review tests and
surface indentation-driven control-flow changes as advisory warnings. Do not
automatically reindent or weaken the protocol. Further prompt-only Task Manager
attempts are not justified by this result alone; any new generation, runtime
validation or source application still needs separate reviewed approval.
