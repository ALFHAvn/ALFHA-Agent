# Proposed persistence-focused coding follow-up

Preparation only. No live generation, candidate execution or source application
is authorized by this document or a saved plan.

## Specific development question

Can Qwen3 complete the original storage function when the confirmed missing-save
failure is given as explicit review feedback? This is one targeted implementation
follow-up, not another multi-model benchmark. A static success would still need
independent review and separately authorized functional checks.

## Exact proposed scope for approval

- **One** Qwen3 4B generation request; no retry or corrective request.
- New disposable repository:
  `[local path redacted]`.
  Its four files are exact copies of the original unfinished tracked fixture.
  Do not copy or expose the delivered hand-authored solution.
- Only original `storage.py` lines 55–61 (the whole complete_task function) may
  be replaced, in isolated review staging. Tests, main.py and README.md are read-only.
- Existing strict region JSON, exact targets, atomic validation and six-operation
  ceiling. Bounded-direct profile: unchanged qwen3:4b, think=false, output cap 4096,
  context 8192, temperature 0, timeout 180 seconds. No default model/profile change.
- Original implementation requirements plus only the explicit missing-save
  feedback from `persistence_followup_request` in task_manager_preparation.py.
  Existing system instructions/scope example/schema/settings are unchanged.
- Preserve exact response, metrics, snapshots/hashes, rejected actions and diff.
  Run AST review and opt-in implementation observations, then inspect ID matching,
  data preservation, persistence-before-success, missing-ID-no-write and errors.
  Observed helper calls must not count as verified functional correctness.
- No tests authored or executed, Docker jobs, source application, new dependencies,
  permission expansion or automatic repairs. The delivered pilot remains untouched.

## Frozen request and fresh approval boundary

Offline preparation saves the exact request/context/schema/template and fixture
hashes in `evaluations/runs/task_manager_persistence_followup_preparation.json`.
It creates no execution grant and cancels its offline handle. The new disposable
baseline is retained clean for the proposed task; temporary staging is discarded.
Fresh IDs may vary only through the existing normalized-template verification.

Before any approved generation, require existing resource/workload checks, current
Ollama/model identity, source/fixture hashes, unchanged normalized request template
and one-use exact confirmation. Stop on any mandatory failure; no automatic retry.
The preparation's historical model pin is not a new availability/identity claim.
No Ollama generation is sent during preparation.

## Offline checks

59/59 focused ALFHA regressions passed, including immutable request-scope feedback,
existing preservation review, advisory persistence diagnostics, saved-report
handling and disposable real-Git staging tests. No full suite repeated for this
small request-data addition. These are not Task Manager candidate tests and do not
establish any improvement in model performance. Separate live approval is needed
before that question can be measured.

## Approved invocation outcome — 2026-10-25

The user approved one request. The one-use operator verified the frozen template
and reached the existing generation resource gate, which rejected readiness:
available physical RAM 3.82 GiB (minimum 4 GiB); Windows commit headroom 8.71 GiB
(minimum 10 GiB). No competing Python process was recorded. **Zero model requests
were dispatched**, no proposal was returned, and model performance was not measured.
This is `infrastructure_resource`, not a model/tool-calling or candidate failure.
No threshold, model, system setting or process was changed; no retry occurred.

The authorization expired without dispatch and live generation remains disabled
by default. The offline handle was cancelled and temporary staging is empty.
Independent source hashes and Git checks confirmed that the original-stub follow-up
repository is clean/unchanged and the delivered pilot still has only its approved
storage.py modification. No candidate execution or source application occurred.

Complete raw evidence: `evaluations/runs/task_manager_persistence_followup_live_result.json`,
preview transcript and consumed marker. Read-only independent closure:
`task_manager_persistence_followup_closure.json`. Raw result SHA256:
`b3753b86520a91c52bb86926b771686baac3c33be02d0261151cca7647b5ab81`.
The frozen preparation and earlier model evidence remain unchanged.

No regression suite was repeated for this documentation-only outcome; 59/59 is
the preceding focused implementation result. The practical next step is for the
user to save/close optional applications or wait for sufficient resources, then
review and explicitly authorize a fresh one-use invocation. Do not restart the
consumed operator or infer permission from a later healthy memory snapshot.

## Fresh separately approved request — actual model result

After the user closed optional apps, read-only readiness passed. Fresh approval
authorized one new invocation; the old rejected invocation was not restarted.
At documentation commit `ce2552c`, the tested Python implementation was verified
unchanged from `7578b04`, the frozen plan/template matched, resource checks and
Ollama API/model digest checks passed, and exactly **one** request was dispatched.

The model produced valid strict JSON with one authorized region edit (1/6 budget),
zero rejected operations and passing AST parsing. However, **the task failed
requirement review**: complete_task loads tasks, sets completed=True and returns
True, but again never invokes save_tasks. This is visible in the exact retained
function, not inferred from a failed runtime test. The new advisory reviewer
correctly reports `needs_revision`. No repair, retry or further request was made.
This observation does not establish why the model omitted the requirement or
prove that feedback can never help. There was no transport truncation, timeout,
token-limit failure, fake proposal, unauthorized action or source modification.

| Measurement | Actual |
| --- | ---: |
| Client response time | 13.406 seconds |
| Ollama total | 13.258 seconds |
| Model loading | 9.706 seconds |
| Prompt processing | 1.168 seconds / 3,182 tokens |
| Generation | 2.332 seconds / 169 tokens |
| Full gated workflow, including inspection | 22.125 seconds |
| Thinking content | None returned |
| Completion | done=true, reason=stop |

No first-token measurement is available for the existing nonstreaming request.
The response stayed below the 4,096-token cap and returned no thinking content;
there is no separate thinking-token counter. Candidate storage SHA256:
`419bdefa7fe19c5ecbc42882302b13effdf42b254b5c16268174f59a8fb9d059`.
Function text/AST is not identical to the previous candidate; the missing-save
failure recurs. Functional correctness was not tested and no test suite/CLI ran.

Exact response, request and metrics are preserved in
`evaluations/runs/task_manager_persistence_followup_fresh_result.json`, SHA256
`0f8da627db10cb6f18b2ccab94c6d104240dcb83497fa88076498bd7a28d6321`.
The same prefix's `_assessment.json`, `_saved_review.json`, `.diff`,
`_closure.json`, `_consumed.json` and `_preview.txt` retain independent review,
candidate snapshots/hashes, combined diff, closure and one-use confirmation.
The previous abort and frozen preparation are unchanged.

Authorization expired, default generation/execution remain disabled, and temporary
staging is empty. Both source repositories are unchanged by generation: the
follow-up baseline is clean and the delivered pilot retains only its approved
hand-authored storage.py modification. No model candidate was executed or applied.
The ALFHA working tree is clean after the outcome documentation commit. No new
regressions were needed for this unchanged-controller run; the preceding focused
implementation result remains 59/59, not a newly executed test result.

Next safe work: make the existing owner-selected requirement diagnostics prominent
in review summaries, so valid JSON/AST and staging readiness cannot obscure an
explicitly failed requirement. Do not repeat prompt-only trials automatically.
Any new model request, runtime check or source application requires new scope and
approval; the already delivered working feature must remain protected.
