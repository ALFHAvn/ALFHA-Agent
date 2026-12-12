# Installed Coder 3B persistence comparison — offline preparation

Question: can an already-installed coding model complete the persistence requirement
under the newer full-function region interface? No generation is authorized here.

## Evidence behind selection

Bounded local GET /api/tags, POST /api/show and GET /api/ps observations verified:

| Installed tag | Advertised size / quantization | Stored bytes | SHA256 |
| --- | --- | --- | --- |
| qwen2.5-coder:3b-instruct-q4_K_M | 3.1B / Q4_K_M | 1,929,912,626 | f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225 |
| qwen2.5-coder:7b-instruct-q4_K_M | 7.6B / Q4_K_M | 4,683,087,561 | dae161e27b0e90dd1856c8bb3209201fd6736d8eb66298e75ed87571486f4364 |

Both advertise completion/tools/insert; neither advertises thinking. Advertised
tools did not ensure reliable native calls in Step 36. No model was downloaded,
loaded or unloaded by these metadata checks. Qwen3 was resident at observation.
Stored sizes are not peak RAM/VRAM requirements or a promise of inference readiness.
Read-only observation: evaluations/runs/persistence_coder_readonly_inventory.json.

Step 38B retained assessment: Qwen3 2/2 static tasks, both coders 1/2. Coder 3B
responses took 11.109 and 4.016 seconds; 7B took 13.672 and 13.938 seconds. The
preserved normalize candidates later both passed 7/12 vectors, versus Qwen3 12/12.
These tiny historical samples do not recommend switching defaults. They justify
trying the smaller installed coder first, without assuming greater coding quality.
Step 38B used exact-text editing, not the current whole-function region selection.

## Exact proposed scope

evaluations/focused_persistence_coder_plan.json contains one complete request
template and disabled authorization. Its task description, prior failed-function
feedback, source snapshots, system instructions, schema and nine host acceptance
cases/eleven calls are identical to the saved Qwen3 bounded-direct correction.
Only the model tag and expected digest change. The quoted earlier Qwen3 function
is context, so this tests a correction task rather than unaided implementation.

Select only the whole complete_task(path, task_id), storage.py original lines55–61,
inside disposable staging. main.py read-only. Six operations, temperature0,
context8192, output4096, think=false, HTTP180 seconds. No retries, native tools,
generated tests, candidate execution, source application or model fallback.
Fresh approval, 4 GiB RAM/10 GiB commit readiness and all exact source/request/model
checks remain mandatory. No automatic model unloading to obtain readiness.

Success requires complete ID matching, state preservation and persistence before
success, not merely JSON or applicable edits. Independently inspect load/save
ordering and write-free missing/error paths; static findings are not functional
proof. Record exact response, timings/counters, candidate hash/diff, scope checks,
completeness, cleanup and authorization expiry. Compare with the preserved Qwen3
correction; do not rerun it. Any functional validation needs separate approval.

## Implementation boundary

The region request/one-use transport now permits explicit selection of this exact
3B tag, in addition to unchanged default Qwen3. No arbitrary model names or 7B
selection are enabled. Selected identity participates in the hashed request,
template rebuild, dependency digest check and response identity validation.
One-use confirmation, loopback endpoint, staging authorization and execution
defaults are unchanged. Model selection itself conveys no live authorization.

## Actual offline checks

44/44 focused request, mocked one-use route and transport tests passed, followed
by one pure frozen-plan invariance test: **45/45 executed checks**, not a full-suite
claim. Tests exercise explicit selection, unchanged default payload, unsupported
tags, mismatched installed digest, mismatched returned model, one-use expiry,
unchanged sources and staging cleanup. All five protected source snapshots matched
afterward; temporary Git staging was empty. No generation or candidate execution
occurred. Generation must still pass fresh 4/10 readiness; regression observations
are not a sustained inference-capacity guarantee.

Frozen plan SHA256:
5ece49a281b8781fb08cf2776813fc5893965ccff8ccb2ac75c308001d56e543.
