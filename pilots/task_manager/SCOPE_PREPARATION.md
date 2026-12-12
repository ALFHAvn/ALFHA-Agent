# Frozen scope-example request — awaiting separate approval

Prepared offline at implementation commit `10d917f`:
`evaluations/runs/task_manager_scope_preparation.json`.

- Plan SHA256: `99206ee69ffe983ac7bcda2f59bf6f3dd9f1c73cd58335d3e71c1d0ea4cab27c`
- Normalized template SHA256: `558604f8096f36ca2aa5a07c1a0456c0e67655800451a542178f87f428ffd918`
- Prompt: `selected-regions-request-1-scope-example-1`.

The JSON preserves the exact system/user messages, schema, source snapshot,
per-file hashes and review criteria. Saved plan data grants no authority. The
offline handle was cancelled; its source flag remains unknown by design, and a
separate snapshot/content comparison confirmed unchanged source. No model
request, candidate execution, source application or Docker job ran.

## Proposed scope

Exactly one local `qwen3:4b` request, with no retry. Use bounded-direct explicitly:
`think=false`, output cap 4096, 180-second HTTP-operation timeout, six-operation
limit. Do not change the default model/profile. Expected model digest is the
historical `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`;
fresh API/identity verification remains mandatory before any approved dispatch.

Read only `main.py`, `storage.py`, `test_storage.py` and `README.md` in the pilot.
Modify only storage lines 55–61 (whole function) and test lines 1–68 (whole module)
inside disposable staging. No new/deleted files or expanded permissions. Strict
v3 line arrays, controller-owned exact targets and atomic validation stay intact.
Fresh region IDs may differ; all other normalized template fields must match.

The sole intended prompt intervention is the opt-in scope-preservation example.
An exact template comparison verified unchanged business request, user message,
JSON schema, settings, source snapshot, scope and regions. The hand-authored Task
Manager reference fixture is NOT included in the model request or used as a new
hidden acceptance criterion. This preserves the previous task review criteria.

Serialized request: 15,726 bytes, including a 675-byte schema. Message text is
13,986 characters; tokenizer count is unavailable. The additional example costs
1,210 serialized bytes relative to the prior actual request. Runtime impact and
coding benefit are unknown; no causal or reliability claims are justified.

## Required post-attempt review

Preserve exact request/response, timing/completion metadata, candidate snapshots
and hashes, rejected operations and combined diff. Independently inspect:

1. Strict proposal validity, authorized applicability and six-operation use.
2. Public function scope and AST parsing; baseline test scaffolding preservation.
3. Persistence, exact ID/boolean behavior, error handling and preservation of data.
4. Complete new tests, including updated-state and no-modification assertions.
5. Incomplete work separately from structural readiness; behavior remains untested.

No automatic repair or corrective request. Stop on mandatory resource, identity,
transport, completion or safety failure. Expire the one-use grant on completion
or abort. Independently verify source/fixture integrity and staging cleanup, then
run appropriate resource-gated regressions. Source application and candidate
execution remain disabled and outside this proposed generation-only approval.

Preparation validation: 19/19 focused request/checklist regressions passed in
34.569 seconds under resource readiness/serialization checks. Full suite not run.
Test evidence: `evaluations/runs/task_manager_scope_preparation_tests.log` and its
readiness JSON. Original fixture/source hashes and the historical model-result
hash remained unchanged. Preparation grants no standing live authorization.
