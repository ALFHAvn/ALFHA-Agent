# Receipt: offline review and one clean alternate-model proposal

Prepared 2026-11-01. The two Qwen receipt attempts are preserved failures and their
feedback cycle remains stopped. No new generation, execution or source change ran.

## What the evidence establishes

- Successful Qwen pricing and both failed receipt requests used identical JSON
  schemas and generation settings. Pricing output contains valid dictionary commas
  under that schema. It does not impose a no-comma restriction inside source strings.
- Receipt failure and correction return identical invalid Python, but different
  wire responses, timestamps and current region IDs. The controller is not replaying
  the archived edit. It correctly rejects the syntax and preserves original files.
- The feedback prompt increased reported input tokens from 1,531 to 3,174. Both
  responses stopped normally below the output cap, without recorded timeout,
  resource-preflight or completion-verification failures. No evidence establishes
  a memory/context failure as the cause of the missing commas.
- Full-draft copying/anchoring and task/context sensitivity are hypotheses. The
  existing observations cannot identify a causal prompt factor or model mechanism.
  Do not add automatic repair or another Qwen feedback iteration to obtain a pass.

Offline analysis is retained in `evaluations/runs/receipt_offline_model_review.json`.
Original reports/candidates, task requirements and independent grading data remain
unchanged. No runtime/controller repair is warranted by this evidence.

## Relevant installed-model evidence, with limits

| Model/task | Actual prior result | Limit |
| --- | --- | --- |
| Qwen3 pricing | Whole function, 12/12 functional vectors, delivered | One small task, no general-reliability inference |
| Qwen3 receipt | Initial plus one approved feedback request both fail syntax | No functional vectors executed |
| Coder3B summary direct/initial work | Scope/completeness failures, including copied module assignment | Compilable proposals were not complete solutions |
| Coder3B checklist summary | 8/8 actual vectors, 16 paired calls | Separate task, not proof checklist caused success |
| Coder3B encoder | 6/6 actual vectors, 12 paired calls | Narrow pure-function success, no receipt evidence |

The summary execution report SHA-256 is
`d3148ce29280628fa5434df10087b52454d5cfd69052ef8f2a6d7487f947ebf4`.
See [summary history](../task_manager/SUMMARY_REVIEW.md) and
[encoder results](../task_manager/CODER_RUNS_FUNCTIONAL_RESULTS.md). Their functional
results were inspected as saved evidence, never rerun or presented as new results.
Coder3B's mixed record supports a bounded transfer question, not switching the
default or assuming a coding-specialized model is better.

Read-only /api/tags and /api/show confirmed installed
`qwen2.5-coder:3b-instruct-q4_K_M`, digest
`f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225`, with
advertised completion/tools/insert capabilities. No load/inference/download or
service changes occurred. The initial sandbox socket check was denied with
WinError10013; that evidence is preserved separately from the successful native
bounded read-only check in `evaluations/runs/receipt_alternative_metadata_native.json`.
This is current metadata availability, not inference-readiness or performance proof.

## Proposed smallest next action

Exactly **one clean Coder3B generation-only request** for the original receipt task,
without the archived failed draft or correction feedback. This is an explicit
per-request choice using the existing model selector, not automatic fallback or a
default-model change. No further Qwen request or new framework is proposed.

Frozen plan: evaluations/order_receipt_coder_plan.json (local archive),
SHA-256 `be2446d06db8e800ddb8710543ed5b9624ae5b17621971983c69c21d377e78ef`.
The original task (local archive), messages, system instructions, JSON schema, source,
permissions, selected function, independent eight cases and options are identical
to the original Qwen request. Only model and expected identity change in the
normalized model template. The feedback trial has a different prompt and is not
the prompt-matched comparison baseline.

Receipt.py whole-function lines4–6 remain the only editable region in isolated
staging. Pricing and README/import stay unchanged. One response, no retries or
corrections, six-operation ceiling, bounded-direct think=false, output4096,
context8192, temperature0, HTTP180 and unchanged 4 GiB RAM/10 GiB commit gate.
Fresh source/model/request checks and one-use confirmation are mandatory. No code/
tests, Docker execution, source application, new permissions or downloads.

Preview only from the ALFHA root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/order_receipt/task.json --model qwen2.5-coder:3b-instruct-q4_K_M --plan evaluations/order_receipt_coder_plan.json --plan-sha256 be2446d06db8e800ddb8710543ed5b9624ae5b17621971983c69c21d377e78ef
```

## Actual validation and decision rules

**69/69 focused mocked/static checks passed**. New coverage verifies the alternate
plan changes only model/identity, retains the original unextended task and all
permissions/criteria, and leaves MODEL=qwen3:4b. Existing model-selection, feedback,
scope, parsing/compilation and inventory checks passed. Same-context verification
and normal CLI preview passed. No full-suite run is claimed. Source/protected
snapshots are unchanged and staging empty; no live model or candidate ran.
Logs/results are retained under `evaluations/runs/order_receipt_coder_*`.

If separately approved, preserve every response, diagnostic, diff and candidate
hash; distinguish valid edits from compilation/requirement success. Any failed
mandatory check aborts without retry. Expire authority and verify cleanup. Compare
only this one observed outcome with the original task, without claiming repeatable
superiority or causality. A useful candidate still needs the separately reviewed
two-module binding and functional execution; current pure policy remains unchanged
and rejects the import/dependency call. Do not build that binding for invalid code.

Approval requested: this one generation-only request, no other consequential action.

## 2026-11-02 launch abort and offline correction

The approved Coder request stopped at plan-digest argument validation, before
staging, confirmation or model dispatch. Zero model requests ran; approval expired
and no relaunch occurred. All six source/protected snapshots matched; temporary
Git staging was empty. Evidence: evaluations/runs/order_receipt_coder_launch_abort.json.
The plan file itself still has the reviewed hash. The old diagnostic does not
retain the received argument shape, so the exact argument corruption mechanism
is unresolved; do not label this a model or Ollama failure.

The CLI now reports missing/non-string/character-count evidence for invalid plan
hashes, retaining strict lowercase-hex validation before file access. No permissions,
timeouts or generation behavior changed. This source edit intentionally invalidates
the old command-source pin: do not replay or silently update the consumed plan.
Before a fresh approval, prepare a new plan with only the reviewed command hash
change and verify its offline preview. Use quoted explicit SHA256 arguments and
compare their length/value before invoking the CLI; do not infer authorization
from a computed file hash. No new live scope is authorized here.

Validation: 43/43 mocked CLI checks passed in 201.185 seconds after readiness
passed, with workload exclusion. Initial restricted-context run: 36 Git fixture
setup permission errors and seven passes; native permitted run completed all43.
No live HTTP generation, candidate execution or source application. Full regression
suite was not run for this diagnostic-only change.
