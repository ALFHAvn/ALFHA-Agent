# Task Manager rename: generated matching-case implementation passes static review

## Useful next capability and ownership
Add an existing-task rename operation in a NEW disposable Task Manager project.
Do not change or reset any prior pilot. Trusted baseline CLI wiring/validation/
lookup/missing-ID handling are authored offline; the model owns only matched-task
no-op handling, title update, persistence and successful boolean return. Existing
completion/load/save code is reference, not a new model success. There is no
claim that a model independently wrote the entire feature or CLI.

The computational-core allocator was delivered under separate approvals; its
source stays intentionally dirty and is snapshot-protected here. Shipment/stats
correction loops remain stopped. This is a different practical task, not evidence
that a prompt intervention caused improvement across different tasks.

## Exact request and one-use scope
Full task: task.json. Complete normalized system/user messages, schema, source and
settings: evaluations/task_manager_rename_plan.json under template.normalized_payload.
Plan SHA256: 4462b819521430cbcc92fe90d2611618dd27f46cdd72537cbbf10419338d8ad8

- Exactly ONE qwen3:4b generation-only request, no retries/corrective requests.
- storage.py line72 ONLY: indented raise inside matched-ID if block. It must be
  replaced with complete correctly indented matching-case logic. No def/outer-loop/
  missing-ID fallback copied into this smaller selection.
- main.py and README are read-only. No tests, extra files/deletions, source apply,
  parser/CLI changes, imports or manual I/O. Existing save_tasks owns storage I/O.
- Existing selected-source-v1 presentation (legacy), untrusted checklist and strict
  v3 line arrays; atomic staging, six-operation limit, timeout180s unchanged.
- Bounded-direct think=false, output4096/context8192, temperature0. Model default
  remains qwen3:4b. No model download or installed-model change.
- Existing same-context coding_review verification/one-use confirmation, source/
  model identity, serialized workload and generation4GiB RAM/10GiB commit checks.
  Fail closed; do not retry unavailable mandatory checks or change thresholds.
- The original Task Manager reference and BOTH delivered projects have explicit
  protected snapshots. Only the new project's three files are sent to the model;
  these snapshots grant no access or editing authority to protected projects.

## Independently fixed acceptance
1. Preserve all source outside selected line72 and every read-only file. Existing
   validation normalizes title, loads tasks, and searches a unique ID. No new API,
   helper, parser option, printing, sorting, task insertion/removal or field reset.
2. If current title equals supplied title, return True WITHOUT save_tasks; preserve
   original JSON bytes. Inputs deliberately use noncanonical JSON in that case,
   so an unnecessary canonicalizing write is observable, not silently accepted.
3. Otherwise change exactly the matched title to title (already outer-trimmed).
   Preserve case, Unicode and internal whitespace.
4. Save the complete updated tasks list via save_tasks(path,tasks) BEFORE returning
   True. Never return None, a record, task list or False on successful update.
   Save errors must propagate, not be swallowed or reported as success.
5. Preserve ID/completed/nested metadata, other fields/tasks and ordering. Missing
   IDs/files return False via the existing fallback and create/write nothing.
6. Invalid/blank titles preserve state through existing error handling. Trusted
   CLI returns0/Renamed: ID on success,1/Task not found: ID on missing,2/existing
   error text on failure; global --file stays before the command.

acceptance.json fixes10 CLI cases/11 calls: first task, completed task, Unicode,
internal spaces, same title, missing ID, missing file, empty title, blank title,
and repeated rename. An additional REQUIRED controlled API save-failure observation
specifies OSError propagation, one save attempt, unchanged persisted data and no
successful return. These are host expectations, not model context or a runnable
execution grant. Do not claim error propagation from happy-path CLI results alone.

Static review independently checks proposal validity/applicability, exact scope,
AST, compilation without execution, save-before-success and no-op branch, return
values and unwanted statements. Static pattern matches/checklist claims are not
functional correctness; unknown requirements remain unknown until independently
observed. Preserve exact response, accepted/rejected edits, diff, candidate hashes,
request/completion/timing data, source verification and final staging cleanup.

## Testing/execution boundary
64/64 focused tests passed after resource readiness: trusted mocked edits in real
temporary Git, immutable CLI/source checks, malformed/unauthorized rejection,
static trusted CLI registration/dispatch inspection, fixed expectations and existing
review/inventory regressions. No source/CLI/storage function or candidate was
invoked. Existing baseline CLI wiring is statically checked, not runtime-verified.
No full suite rerun for fixture/test-only preparation; prior1101/1101 remains the
last full-run result. Frozen plan passed the existing same-context verifier without
transport. New pilot clean; isolated staging empty; delivered pilots untouched.

Current exact Task Manager execution profiles do NOT support these new source
hashes/API. Pure-function policy is also inappropriate for imported filesystem
storage modules. This is a known execution-support boundary, not a model defect
or permission to broaden policy. Only after a useful exact candidate exists should
a minimal binding to existing restricted CLI/storage observers and the controlled
save-failure case be reviewed separately. No executor/security/registry change,
Docker probes/jobs or native generated-code execution is part of preparation.

## Decision
Request explicit approval for ONE frozen generation-only attempt. Never run or
apply the result under that approval. If incomplete, diagnose the precise missing
requirement without silently repairing it or opening an automatic correction loop.
If statically complete, request separately reviewed offline validation binding,
then separate actual execution approval, then separate exact source delivery.


## Actual approved request from a08cf5e

Exactly one Qwen3 request completed in12.000s, valid applicable authorized edit1/6,
no rejections or retries. Model/source/resource/completion checks passed. Ollama
reported done=true/reason=stop, prompt2396tokens/output538tokens, load3.7062673s,
prompt0.827061s, generation7.293646s, thinking characters0. First-token time not
observable; no timeout or truncation recorded.

The candidate returns True before saving for an identical title; otherwise assigns
only task['title'], calls save_tasks(path,tasks), and returns True after saving.
No added catch swallows save failures. Independent parsing, compilation WITHOUT
execution, exact prefix/suffix and read-only file preservation passed; required
operations/order and bool returns are supported by source inspection. These are
static findings only: ZERO CLI cases or controlled failure observations ran.

The model checklist signature text lacks def/colon and triggers the existing
viewer advisory; actual source signature is unchanged/valid. Do not mistake a
checklist warning for a source compile failure or a valid checklist for correctness.

Exact source hashes:
- storage.py:d5494c37c12d85b906b02d178758586097059ae24bf429a0800640d191fbfb5e
- read-only main.py:3b5937ef8379083bfc8507f4364345e05c57fe0beb36592cbd25a48f8667b3dd
Native report SHA256:
0e11dbe514920675cd311d8e2eaf3e38b469ba11295176d70c81d12b32da3812

Full response/metadata, exact candidate snapshots, diff, static assessment and
closure are preserved in evaluations/runs/task_manager_rename_* (native_report.json,
live_result.json, live_consumed.json, live_console.log, candidate_storage.py.txt,
candidate_main.py.txt, response.json.txt, combined.diff, independent_assessment.json,
review.txt and closure.json). Authorization expired, native transport/client closed,
default live generation stayed disabled, source snapshots unchanged and staging
empty. No candidate execution, candidate tests or source application. Post-generation
resource readiness passed and64/64 focused trusted mocked/static regressions passed;
full suite not rerun. This is model-owned matched-record logic inside trusted
validation/search/CLI scaffolding, not independent full-function or project success.

Next proposal: VALIDATION_REVIEW.md; current execution profiles remain unchanged.


## Actual functional verification

The separately approved batch frome36b8b6 passed all11 jobs/12calls after11fresh
mandatory probes, including persistence, metadata preservation, exact no-op bytes,
repeated rename and save-error propagation. See VALIDATION_REVIEW.md for complete
actual evidence and limitations. Source remains the original clean stub; exact
storage.py-only supervised delivery is prepared separately in APPLICATION_REVIEW.md.
No source application or new generation permission follows from functional success.


## Supervised delivery completed

The separate storage.py-only approval fromcf2fd03 was applied successfully to the
disposable rename project: exact tested hash, metadata and unrelated files verified;
no restoration needed. See APPLICATION_REVIEW.md for complete closure. The pilot
intentionally retains M storage.py and unchanged history; all one-use authorities
expired. No code/tests ran during delivery. Preserve accepted work and original
reports; old source-frozen generation pins are stale by design. No automatic apply,
new generation or candidate execution is enabled.
