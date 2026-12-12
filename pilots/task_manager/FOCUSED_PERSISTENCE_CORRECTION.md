# Proposed one-request persistence correction

Offline preparation only; fresh generation approval required. No failed candidate
was applied to a source repository and no correction code was authored for the model.

Exact plan: `evaluations/focused_persistence_correction_plan.json`, SHA256
`aeae79b870faf4a645568fb72d768133e4ca1a6be4e071f46fe6b4c7754c48f0`.

## Intended change and fixed boundary

The earlier function-focused response preserved the declaration but omitted saving.
This request appends only the exact previous function and the existing trusted
requirement feedback to the original task description. It identifies the failed
persistence-before-success requirement and asks for one corrected complete function.
This is a feedback-driven correction, not an unassisted first attempt or a new
proof that prompting improves reliability.

Prior storage.py hash:
`eba6b38b7b7640ea6af718d3152414c1340461e060e668f16a983470f830be1e`.
The frozen plan pins its actual response report hash and includes the exact helper
diagnostic, not a reconstructed error or an inserted save statement. Quoted candidate
source is context data, never editing authority.

The source remains the same clean, unsolved `workspace/focused-persistence-pilot`.
Only the whole complete_task(path, task_id) function in storage.py, original lines
55–61, is editable inside isolated staging. main.py is read-only; imports and
load/save/add helpers remain untouched. No new files or test authoring.

Same Qwen3 4B identity, function-focused-v1 system presentation and strict v3 JSON
schema. Bounded-direct settings remain think=false, 4,096 output tokens, context
8,192, temperature zero, HTTP timeout 180 seconds, six-operation ceiling. Exactly
one response, no automatic retries/corrective loop, execution or source application.

Acceptance remains the original host-only nine storage cases/eleven calls, manifest
SHA256 `e299fd25285570d86a5486d6097c45fbb47069caa76dc0df33d84130a8a60e01`.
No expected results or vectors were changed or placed in the model payload.
Static review must inspect reachable saving before success, ID matching and
write-free missing/error paths; a save call somewhere is not proof of correctness.
Any later functional execution requires a reviewed candidate hash and separate
Docker approval. No execution profile was added preemptively.

## Actual offline verification

Fresh preview preparation confirmed unchanged source snapshot, target region,
file hashes, permissions, model, response schema and generation settings. The
preparation handle was cancelled; original sources matched and staging was empty.
32/32 existing persistence-review tests passed under regression readiness; no
model or candidate program executed and no runtime framework was added.

A single read-only generation observation passed at about 4.45 GiB available RAM
and 19.35 GiB commit headroom. No model was loaded and no sustained-stability claim
is made. Recheck the unchanged 4/10 gate and all model/source/request/completion
checks before dispatch. Stop on mandatory failure and expire authority on exit.
Preserve the old failure and the new outcome separately, even if correction fails.

If approved, record exact request/response, timing, candidate hashes/diff, accepted
or rejected operations, requirement assessment and cleanup. A repeated omission
should trigger strategy review rather than another automatic prompt variant.
