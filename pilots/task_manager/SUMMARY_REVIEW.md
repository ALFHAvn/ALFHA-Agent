# Task summary helper: generation completed, static task failed

The single separately approved invocation at **3f8841c** completed in 9.562s.
One applicable compilable edit failed requirements: extra module-level content
overrides SUMMARY_VERSION and total is never updated. Authority/transport expired,
no retry/execution/application. The packet/command below are consumed scope, not
permission for another request. No hand repair or independent success is claimed.

Search-correction trials are stopped. This is a different, useful pure helper,
not another search prompt or benchmark framework. Installed Coder3B previously
passed the unrelated encoder's fixed Docker checks (CODER_RUNS_FUNCTIONAL_RESULTS.md).
That limited evidence motivates one transfer question; it does not prove general
model superiority. Qwen3 remains ALFHA's default.

## Task and frozen scope

Implement `summarize_tasks(tasks)`: return a fresh dict with exactly total, pending
and completed counts. Inputs are task dictionaries with boolean completed fields.
Count records without modifying the list, dictionaries or nested metadata. Empty
input returns zeros. Counts must be integers, not booleans. Invalid input handling
is outside scope. No storage I/O, CLI wiring, imports, helpers or tests are needed.
The CLI stats command is **not** implemented or evaluated in this task.

Owned disposable source: `workspace/task-manager-summary-pilot`, initial commit
`abe9a894f08ffc014e282486cfc07e46e941170a`, branch `codex/task-summary-pilot`.
Trusted scaffold parses/compiles but intentionally raises NotImplementedError;
it is not a working implementation or model success. Baseline bytes are tracked as
`pilots/task_manager/summary_baseline.py.txt`, SHA256
`16c08ebb718a352981e07b61e99cb0f0dab1e55553c35fc0e6bd6df9da7ea372`.

Read summary.py and README.md; modify **only the complete function at summary.py
lines6–7** in disposable staging. Preserve SUMMARY_VERSION and all surrounding
bytes. README is read-only. Existing Task Manager projects are untouched.

Plan: `evaluations/task_manager_summary_plan.json`, SHA256
`94a8ef243d448ca049e4733916114c14a809fc8b6c23fc049f7f1e7301410377`.
Task: `pilots/task_manager/summary_task.json`. Independent expectations:
`pilots/task_manager/summary_acceptance.json`, SHA256
`33846d66783741b91ec5537ffde6df8b3a3c66772d041f8bdbd5d75b4ebd542e`.
Exact messages, schema, source hashes and permission snapshot are frozen in the plan.

Propose **one generation-only request**, explicitly selecting
`qwen2.5-coder:3b-instruct-q4_K_M`, digest
`f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225`.
Fresh availability/identity verification is required; preparation does not claim
current model residency or live readiness. No download or default change.
Reuse whole-function presentation, strict v3 region JSON, six-operation ceiling,
atomic validation, bounded-direct settings, output4096/context8192, temperature0,
HTTP180 timeout, generation 4 GiB RAM/10 GiB commit thresholds and workload exclusion.
Stop on mandatory failure. No retries, candidate execution or source application.

## Acceptance and later execution boundary

Measure JSON validity, applicable changes, complete function/signature, parsing and
compilation, source-scope preservation and requirement review separately. Static
acceptance cannot establish correct counts or input preservation.
Eight fixed independent vectors cover empty, single pending/completed, all pending,
all completed, mixed, nested metadata and another order/count distribution. They
are test **data**, not executable candidate jobs. No candidate or new Docker profile
is available. Review worker/policy compatibility, exact hashes, return types and
input-preservation grading after a candidate exists. Unsupported candidate policy
must be rejected, not loosened. Any functional execution requires separate approval.

If the model fails, retain the specific evidence without retrying or hand-repairing
it into an independent success. If it succeeds statically, consider separately
authorized functional validation before any delivery discussion. Do not infer
reliability or change the default model from one result.

## Single launch after explicit approval only

From `[local path redacted]`:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/summary_task.json --model qwen2.5-coder:3b-instruct-q4_K_M --plan evaluations/task_manager_summary_plan.json --plan-sha256 94a8ef243d448ca049e4733916114c14a809fc8b6c23fc049f7f1e7301410377 --generate --model-digest f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225
```

The existing verifier checks root/PID/Temp context, source, task, command and
template before/after exact fresh confirmation in one process. No separate
verifier or temporary-directory discovery. Source reports cannot renew approval.
Preserve exact response, candidate snapshots/hashes, diff, diagnostics and timings;
verify authorization expiry, source integrity and staging cleanup after any outcome.

## Actual offline verification

37/37 trusted/mocked workflow and inventory tests passed after regression readiness
passed. They cover the frozen scaffold/vector identities, one-function mock edit,
read-only files, parsing/compilation reporting, source integrity, context mismatch,
rejection and one-use cleanup. The hand-authored mock solution is not an independent
model result, and no functional tests or model code ran.
Real preview exited0 with transport, dependency API and confirmation blocked:
zero requests/budget use, existing pilots and new scaffold state unchanged, staging
empty. Evidence is retained under `evaluations/runs/task_summary_*`. No new
production/controller or execution infrastructure was added. No full-suite claim.

## Actual approved generation and independent review

Exactly one real `qwen2.5-coder:3b-instruct-q4_K_M` request completed in **9.562s**,
done=true/stop, 872 prompt tokens and 231 generated tokens. Ollama reported loading
6.8070s, prompt processing0.2921s and generation2.3043s. No visible thinking text;
thinking-token count and time to first token unavailable. Mandatory resource,
model/source/request/completion and same-context checks passed; no recorded timeout
or safety-verification failure. Default model remains Qwen3.

| Independent check | Actual result |
| --- | --- |
| Valid JSON / applicable region edit | Passed; one edit, budget1/6 |
| Parsing / compilation without execution | Passed |
| Complete function signature | Preserved |
| Exact bytes outside selected region / read-only README | Preserved |
| Function-only replacement | Failed; module description and assignment inserted |
| SUMMARY_VERSION preserved | Failed; new assignment3 follows original assignment1 |
| Total count implemented | Failed; total initialized0, never updated, returned unchanged |
| Overall static completion | **Failed** |
| Functional vectors | **0 executed; all 8 unexecuted** |

The replacement reproduced module context before the function and introduced
`SUMMARY_VERSION = 3`. Original outside-region bytes were preserved, but an added
module-level assignment changes the binding; byte containment is not semantic
preservation. This was not an unauthorized path or out-of-range byte write.
The chosen value matches the JSON envelope version, but no evidence establishes
why the model chose it. Inside the function only pending/completed are incremented;
the single total store assigns integer0 and the return uses that same name. This
static omission contradicts nonempty-input requirements; no functional vectors
were run or scored to make the finding.

Candidate summary.py SHA256:
`68340702a4ab609188aa113be7a3867041e58c21eeb09b6e9e9d51df658c5ccb`.
README SHA256: `696ce30d129963240daf6553dc720dd9f184f17d9d52414ea0492fe9b1d1530d`.
Exact native report SHA256:
`3430e67e7501d9cee0d16c3b8a4a3878f562be917561d6c13d750a5a86ebf89e`.
No rejected proposals, invalid JSON, unauthorized paths, recovered calls or native
tool calls (one structured-response interface). Original/context projects and
summary scaffold matched frozen snapshots, staging empty, client closed,
authorization/transport expired and default generation stayed disabled. Policies
unchanged; no candidate execution, source application or Docker activity/inventory
claim. 13/13 appropriate post-run trusted/mock regressions passed after readiness.
No new full-suite or functional correctness claim.

Complete evidence under `evaluations/runs/task_summary_*`: consumed.json,
live_console.log, exact live_result.json, request.json, response.json,
response_content.txt, proposal.json, summary.py.txt, README.md.txt, diff.txt,
assessment.json, post_readiness.json and post_tests.log/.json. Exact snapshots are
retained without repair; original fixture/acceptance and older evidence unchanged.

Decision: do not execute or deliver a visibly noncompliant candidate, repeat this
generation automatically, or infer a default-model change. Next safe work is offline
review of function-scope copying and omitted required effects using existing
tools. Do not turn a hand-authored fix or a compilable proposal into model success.

## Requirements-to-implementation comparison: prepared only

The preserved summary failure left total at0 and copied module-level assignments;
the earlier persistence snapshot changed a flag without saving, and search edits
changed text without resolving list-only placement. These are missing operations,
misunderstood effects and unrequested additions, not evidence of unauthorized file
writes. Snapshot hashes/findings are retained in
evaluations/runs/implementation_checklist_failure_review.json. Model reasoning and
the causes of these omissions remain unverified.

The smallest implemented intervention is an opt-in **one-response implementation
checklist**, described in CODING_REVIEW.md. No extra planning call, agent, tool,
retry or execution step is introduced. The model supplies a brief signature,
required operations, behavior, edge cases, forbidden changes and proposed checks
before edits. Only strict version/changes data reach the existing stager. Model
planning text is separately retained/displayed as untrusted, never used as an oracle
or permission. Independent acceptance files, vectors and hashes are unchanged.

### Fixed proposed live scope (approval required)

Comparison: `evaluations/task_manager_summary_comparison.json`, SHA256
`38d6b6fec58645a38edbb977901744f0b4a039410fd1dcfad9a7dbb3b147ee6b`.
Two fresh requests, in this fixed order:

1. Direct coding, `evaluations/task_manager_summary_direct_plan.json`, SHA256
   `ab28adb311b74b6e02d6ac48a01598f3a468d5660b2f3df2a3a622a069512faa`.
2. Checklist-assisted coding, `evaluations/task_manager_summary_checklist_plan.json`,
   SHA256 `a439498041b52b264c1a6ab03c4aa77769fca7c316c8ab8b95a2ef6fdb76a536`.

Each cell permits at most one request, no retries, six edit operations, same exact
Coder3B tag/digest as the summary task above. Qwen3 remains the default. Both start
from the unchanged unimplemented summary source, with the exact same user task,
function-focused context, lines6–7 scope, read-only README and independent eight
vectors. No previous candidate, failure diagnostic, expected vectors or worked
solution is fed to either model request. The earlier failed result is not reused
as the direct score.

Only checklist instructions, its strict schema field and prompt-version label
differ. Model/settings/think=false, context8192/output4096, temperature0, HTTP180
timeout, 4 GiB/10 GiB generation readiness, source hashes and permission checks are
identical. Checklist overhead consumes the same cap. Stop before any remaining
cell on mandatory resource/identity/source/request/context/completion/cleanup
failure. A completed bad coding proposal is recorded, not retried; the next approved
cell is independent and starts from the original untouched source.

No candidate execution, generated tests, Docker jobs, source application, model
download/default change or policy expansion is included. Functional execution may
be proposed only after inspecting a retained eligible candidate under separate
approval; unsupported policy stays rejected.

### Independent evaluation and decision

Report separately: JSON/checklist shape, applicability/actual edits, parsing and
compilation, function/global preservation, total/pending/completed completeness,
return keys/types, empty case and input preservation, timing/tokens/completion and
infrastructure failures. Model checklist coverage and correspondence with code are
claims to review, not proof. A polished plan with missing total still fails task
acceptance. Do not let a model plan replace any owner criterion or expected result.

Static completion is not functional correctness; all eight vectors remain
unexecuted in this proposed generation phase. If either candidate appears complete,
review separately authorized functional validation before discussing integration.
If not, retain the exact failure without hand-repairing or automatically repeating
the comparison. One attempt per mode with fixed order cannot establish general
reliability or causality; report the small-sample/order limitations.

### Same-process launch after separate approval only

Run these existing entry points from `[local path redacted]` only after approval,
serially, respecting the stop rule. Each verifies the same-process root/PID/Temp,
pinned command/task/acceptance and fresh source/template before and after exact
confirmation. No external verifier or temporary-directory discovery is needed.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/summary_task.json --model qwen2.5-coder:3b-instruct-q4_K_M --plan evaluations/task_manager_summary_direct_plan.json --plan-sha256 ab28adb311b74b6e02d6ac48a01598f3a468d5660b2f3df2a3a622a069512faa --generate --model-digest f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/summary_task.json --model qwen2.5-coder:3b-instruct-q4_K_M --plan evaluations/task_manager_summary_checklist_plan.json --plan-sha256 a439498041b52b264c1a6ab03c4aa77769fca7c316c8ab8b95a2ef6fdb76a536 --generate --model-digest f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225
```

Only the current invocation's fresh digest can be confirmed. Each authorization
expires on completion/abort; saved plans/results cannot restore it. Preserve both
exact requests/responses, raw checklist, candidates/hashes/diffs, rejected actions,
independent assessments and expiration/source/cleanup evidence. No persistent mode.

### Actual offline verification

99/99 broader request/workflow/generation/plan/inventory tests passed, then 109/109
overlapping final review/security checks passed. Tests include unchanged direct
payloads, malformed/oversized/missing/extra checklist fields, claimed test-success
text with no authority, forged saved grants, exact edit-envelope projection,
request-mode tampering, source protection and one-use expiry. No full-suite claim.
Both real previews exited0 with transport, dependency API and confirmation blocked:
zero requests/budget use, sources and historical evidence unchanged, staging empty.
Evidence: evaluations/runs/implementation_checklist_* and
summary_checklist_comparison_preparation.json plus both preview logs.
No coding-performance claim exists; both comparison cells remain unauthorized.

### Approved comparison aborted before generation

The approved invocation at **e47151a** stopped during the direct cell's mandatory
generation resource screen. Available physical RAM was **3.26 GiB**, below the
unchanged 4 GiB threshold; commit headroom **17.37 GiB** passed the 10 GiB screen.
No other Python workload was observed. No process, model, threshold or Windows
setting was changed. The observation does not establish which application owns
the memory or sustained readiness after freeing it.

**Zero model requests** were sent. The direct launcher stopped before transport
creation and model dependency checks. Its in-memory grant expired without dispatch.
The checklist cell was not launched, following the fixed stop rule. The entire
comparison authorization expired on abort; saved packets do not permit resumption.
Both coding outcomes are unattempted, with no candidates, model plans, token/timing
results or score. This is an infrastructure/resource blocker, not a model failure.
No retry, candidate execution, Docker job or source application occurred.

Exact source snapshots/independent acceptance and historical evidence remain
unchanged, default Qwen3 and blocked live mode unchanged, staging empty.
6/6 trusted/mock post-abort checks passed after the separate regression profile
(2 GiB RAM/4 GiB commit) passed; that does not bypass the failed generation profile.
No new full-suite or model-quality result is claimed. Evidence:
evaluations/runs/summary_comparison_consumed.json, direct_console.log,
direct_result.json, result.json and post_readiness.json/post_tests.log/.json
(all filenames use the summary_comparison_ prefix). Exact direct native report SHA256:
`1be89b922083b78aca4b9529f22c21168e507a9cd1fb813a6e317a21fe423a6e`.

Do not restart this invocation. A future fresh comparison requires explicit new
approval and passing resource checks. Preserve the aborted evidence and original
criteria; no readiness threshold reduction or extra model call is authorized.

### Fresh approved comparison completed

After the user closed optional apps and explicitly asked for a fresh attempt,
the unchanged two-cell packet was invoked from **56a39da**. Previous abort evidence
was preserved. Both fresh requests completed with all mandatory resource, model,
source, template, context, completion and cleanup checks passing. No retries.
Nothing from the direct response was supplied to the checklist cell; both used the
same untouched scaffold and independent acceptance. The actual results are:

| Measure | Direct | Checklist-assisted |
| --- | --- | --- |
| Response time | 12.203s | 6.516s |
| Prompt/generated tokens | 872 / 196 | 997 / 559 |
| Reported model loading | 9.4552s | 0.0252s |
| Reported token generation | 1.9523s | 5.6433s |
| Valid proposal / applicable edit | Yes / one | Yes / one |
| Budget | 1/6 | 1/6 |
| Parsing / compilation | Passed | Passed |
| Outside-region bytes / README | Preserved | Preserved |
| Function-only scope / SUMMARY_VERSION | Failed; inserted module context and assignment3 | Preserved |
| Independent static task review | **Failed** | **Passed as a candidate only** |
| Functional vectors | 0 executed; eight unexecuted | 0 executed; eight unexecuted |

Both finished with done=true/stop and no visible thinking text. Time to first token
and thinking-token counts were unavailable. Fixed order/loading differences prevent
interpreting the shorter checklist wall time as faster reasoning. It emitted more
tokens and spent more time generating them. No reliability or causal improvement
is established by one sample per mode.

The direct implementation appears to count correctly on source review, but it
again copied the module description and inserted SUMMARY_VERSION=3. Unchanged
outside-region bytes do not satisfy the independent global-preservation contract.
The checklist candidate replaces only the function, returns a fresh dictionary
using len(tasks), and accumulates pending/completed from boolean flags. Source
review found no input mutation or I/O. Its unused local total=0 is harmless to
the returned total expression; it must not be misgraded as the earlier candidate
which actually returned zero. These observations are **not executed vector results**.

The model checklist was well-formed but only partly useful: required_operations
contains replace_region rather than implementation computations, its signature
text is malformed as Python (the actual code signature is valid), it adds an
out-of-domain invalid-input edge case, and its proposed verification incorrectly
requires NotImplementedError. It is retained verbatim and never alters acceptance.
Do not execute its proposed checks or adopt them as a test specification.

Candidate summary.py hashes:

- Direct: `a8bd1e725a5ae248d2c94cb51d98aca3f0b72fc4070371860eeb185e51e20649`.
- Checklist: `9ed112f641633bc9fdf9c9d0c29c5971f986772ceced6034ff7c593f605ab946`.
- Both README: `696ce30d129963240daf6553dc720dd9f184f17d9d52414ea0492fe9b1d1530d`.

Exact native report hashes:

- Direct: `69df67a512cb1cd58d3eee682f6221261988cb25550ad6b11371a6b271a98811`.
- Checklist: `9d70af051ba9c2bfa9389d8d1a2a8e2c661adb058dc944c75d45bbe537d8ec14`.

Two model requests total, zero rejected actions/invalid JSON/unauthorized paths,
zero native tool calls/recovered calls (structured response protocol). All grants
and transports expired, default generation stayed blocked, default Qwen3 unchanged,
client cleanup completed, original/context/scaffold states and independent acceptance
unchanged, host staging empty. No candidate code or generated tests executed, no
source application or Docker activity; no fresh Docker inventory/probe claim.
9/9 focused post-run trusted/mock regressions passed after readiness passed.
No new full-suite claim. A pure offline policy check accepted each exact retained
function slice; that is not whole-module or registered-worker execution approval.

Complete evidence uses the new `evaluations/runs/summary_comparison_fresh1_*`
prefix: consumed.json, direct/checklist_console.log, exact direct/checklist_result.json,
per-cell request/response/proposal/response_content/diff and source snapshots, result.json,
checkpoint.json and post_readiness.json/post_tests.log/.json. The earlier partial
checkpoint is historical progress only; result/closure records complete expiration.
No candidate was repaired, no grading requirement changed, and no earlier abort
or historical attempt was reused as a fresh result.

Decision: leave checklist mode opt-in. Do not execute the direct candidate or count
static review as functional success. Next prepare a separate exact-hash review of
the promising checklist candidate and eight original vectors using the existing
Docker worker/policy where supported. Execution, any policy/binding changes and
source delivery retain their separate review/approval boundaries. Do not infer
general planning effectiveness or switch the default model from this comparison.

### Functional execution feasibility: offline binding review, not execution approval

Exact checklist candidate and all eight original vectors were inspected without
execution. Whole summary.py hash remains
`9ed112f641633bc9fdf9c9d0c29c5971f986772ceced6034ff7c593f605ab946`.
Its exact function lines6–15 hash is
`083a898face480f93f2696e413338c85f664cd379cbef7bd8f80fbc873e06a1f`.
The function is an exact retained-source slice, not dedented, repaired or unparsed.
Both identities must be bound before any future job. Fixed acceptance hash remains
`33846d66783741b91ec5537ffde6df8b3a3c66772d041f8bdbd5d75b4ebd542e`.

Review packet: evaluations/runs/task_summary_execution_binding_review.json,
SHA256 `039921b1fe11a41dbf1d236906e8c4430a377bc2f079d72f8b18e1e0930e9330`.
It is a design/data packet with every authorization false, not a worker request.

Two concrete blockers prevent running the complete frozen contract unchanged:

1. The task is unregistered; normal worker request construction rejects it before
   backend use. No registry entry or new callable scope has been added.
2. Existing observations include fresh-list identity, not fresh-dictionary identity.
   Correct synthetic dictionary observations can pass the old grader without
   measuring whether two calls reuse the same result object. Do not reinterpret
   that as full acceptance or weaken the fresh-dict requirement.

The proposed smallest implementation is a disabled-by-default, exact-hash-bound
profile-specific trusted wrapper and strict host grader using the existing policy,
Docker transport and eleven probes. Keep generic task behavior unchanged. Add only
the needed dictionary-identity observation; no allowed AST/builtin/method additions,
candidate code edits, host file access or security-limit changes.

Proposed later execution scope is **one disposable Docker job**, eight original
vectors and **at most sixteen predefined candidate calls**. Each vector uses two
calls in one isolated namespace, fresh copied inputs per call, and retains both
actual result references to measure distinct dictionary identity. Snapshot the
first plain result before the second call; grade both values and both input states
on the host. Reset the namespace between vectors. If the first call fails, do not
retry it; the second planned identity check can be skipped and failure recorded.
These paired calls are not retries. No expected results/grades are sent to candidate
globals or container input. Candidate text/outputs cannot define grading decisions.

Before any separately approved execution: fresh Docker host 2 GiB RAM/4 GiB commit
readiness, existing bounded service readiness, definitive inventory, approved pinned
image and all eleven fresh isolation probes. Preserve CPU1/memory256MiB/PID16/wall2s/
tmpfs1MiB/output64KiB, non-root/read-only/no-network/no-host-mount/cap/seccomp policies,
native transport lock ownership, timeout cleanup and strict native verification.
Missing evidence or mismatch stops the job; no retry or Windows candidate execution.

28/28 host-only worker/protocol/grader/inventory tests passed. Synthetic frames
verify count/key/type checks (False cannot stand in for integer0) and nested input
preservation; they also document the missing identity measurement and unregistered
task rejection. These are not candidate functional results. Zero model requests,
Docker jobs/probes or candidate calls occurred. Evidence:
evaluations/runs/summary_execution_review_* and summary_execution_review_function.py.txt.

**Approval requested next: offline-only implementation of this binding and trusted
identity measurement, using mocks/trusted fixtures.** This extends the reviewed
execution-task scope, so the existing approval boundary applies even though default
execution stays disabled. Do not execute the candidate, alter vectors/code, expand
Python policy or source permissions, or apply changes. After tested implementation,
present a separate execution review and obtain fresh approval before running it.

### Approved offline binding implemented (execution still blocked)

The exact-hash profile is now `evaluations/task_summary_profile.py`, with a
container-only trusted observer in `evaluations/task_summary_worker.py`. It binds
the whole module, exact lines 6–15 and original acceptance bytes to the three
identities above. Generic task registration, Python allowlists, existing workers,
Docker restrictions and default model are unchanged. The profile has no execution
entry point: `execute()` always returns blocked. A serialized job never grants
authority, and changing its authorization field invalidates it.

Two planned calls per vector use separate copied inputs in one namespace. The
worker snapshots the first value and input before the second call, keeps both
actual references, and reports exact-dict identity separation. Namespace state is
reset between vectors. First-call failure skips the second. Candidate globals
contain only the established pure builtins, not expected answers or grading code.
The host grades both results, exact integer types/keys, nested input preservation
and the trusted identity observation. Missing or forged fields fail closed.

The public grader additionally reuses the established strict before/after runtime
identity, container inspection, command/resource, output and cleanup checks.
Missing evidence cannot produce a pass. Profile/program hashes cover the trusted
observer, policy/bootstrap, acceptance and existing transport/security components.

Offline checks: **44/44** focused binding/worker/inventory tests passed, then
**116/116** relevant regression checks passed in the normal Windows context.
The first broader run in the restricted runner had seven existing functional
controller failures involving its temporary workspaces; the same 116 checks
passed outside that context. This is not proof of resolving that runner-context
limitation. Resource readiness passed before testing (about 7.8 GiB RAM and
20.4 GiB commit headroom). No live requests, candidate calls, Docker jobs or probes
ran. Mocked successful observations are protocol tests, not functional evidence.

Separate execution review:
`evaluations/runs/task_summary_bound_execution_review.json`, SHA-256
`479fef1117198a86fd14af0a84ca8dc155e1941dd477930194b7eea8d136368a`.
It contains one frozen job with eight vectors and at most sixteen predefined
calls; all execution/generation/application authorization is false. Fresh probes,
readiness, pinned-image/inventory checks and runtime verification are still
mandatory before any separately approved execution. Native transport owns the
workload lock. No failed job or isolation verification may be retried.

Limitations: the new observer has only host-side text/schema/mock coverage so far;
its real Docker behavior and this candidate's functional correctness remain
unverified. Paired identity checks establish distinct results for the prescribed
calls, not arbitrary future invocations. Source delivery remains unauthorized.

### Approved execution aborted before probes: deterministic preparation fix

The single approved invocation from e7af4f2 stopped at job validation. **Zero
candidate jobs, zero candidate calls and zero isolation probes ran; all eight
vectors remain unexecuted.** Authorization expired. Sources were unchanged,
staging empty, default execution blocked, and final mandatory Docker inventory
definitively empty. Bounded read-only readiness polling observed one 3-second
wake-up timeout followed by success; the separate final inventory succeeded.

Evidence: evaluations/runs/task_summary_approved_execution_result.json,
task_summary_aborted_binding_diagnosis.json and task_summary_program_mismatch.diff.
The candidate, acceptance and profile hashes matched. Worker program hashes did
not: the reused bootstrap emitted Python sets using repr(), whose ordering varies
between processes. Exact diff evidence isolates differences to trusted policy-set
literal order. This was a preparation defect, not a functional or isolation result.
The original frozen packet and failed attempt remain unchanged.

The narrow offline correction canonicalizes only the six named trusted policy
assignments while preserving their values and exact candidate text. Generic worker
generation is unchanged. 45/45 focused binding, protocol and inventory checks
passed after resource readiness passed; a new deterministic test verifies identical
program hashes in fresh processes with two distinct Python hash seeds. No retry,
candidate execution, live generation or additional Docker jobs occurred.

Fresh approval is required for the corrected packet:
evaluations/runs/task_summary_corrected_execution_review.json, SHA-256
`dc81921f908366f57aadfc86eed155d5863846b5d3bc230103ff213f8344884d`.
Scope remains one Docker job, eight original vectors, at most sixteen calls, after
all eleven fresh probes and unchanged readiness/runtime safeguards. No functional
success or real-worker validation is claimed.

### Corrected approved execution: eight functional vectors passed

One fresh approved invocation from c8ab8eb completed exactly one Docker job and
sixteen predefined calls. All **8/8 vectors passed**, both calls per vector:
empty, one_pending, one_completed, all_pending, all_completed, mixed,
metadata_preserved and order_independent. Each returned the exact count dictionary
with integer values, preserved its complete input, and returned a distinct dict
across the paired calls. No vector remains unexecuted. No code was repaired,
generated anew, applied to sources, or executed natively on Windows.

All **11/11 fresh isolation probes passed**: normal calculations, timeout, network
denial, host-file denial, memory/CPU/process limits, read-only non-root execution,
output limits, unsafe-configuration rejection and cleanup. Current runtime
verification passed before and after execution; the existing strict grader accepted
the container inspection, identity, command/resource and cleanup evidence. Worker
duration was about 0.531 seconds, exit 0, with no timeout, truncated output,
incomplete I/O, runtime error or recorded security anomaly.

Full evidence: evaluations/runs/task_summary_corrected_execution_result.json,
SHA-256 `d3148ce29280628fa5434df10087b52454d5cfd69052ef8f2a6d7487f947ebf4`.
The previous aborted report and original packets remain intact. Authorization
expired, default execution remains disabled, protected sources were unchanged,
temporary staging was empty and final definitive Docker inventory was empty.
Post-run readiness passed and **117/117 relevant offline regression checks passed**;
the full repository suite was not run. Regression evidence is retained separately
in task_summary_execution_regression.json and task_summary_execution_post_readiness.json.

This establishes functional correctness for the independently Coder3B-generated
checklist candidate on these fixed cases, including paired identity observations.
It does not establish general model reliability or that planning caused the success.
The direct comparison candidate still failed static scope requirements. Default
model and source-application permissions are unchanged; summary source still holds
the original unimplemented scaffold.

Next practical work: use the requirement-coverage lessons in normal review-only
coding preparation, retaining independent acceptance and clear scope checks. Avoid
another benchmark or execution-profile expansion without a concrete coding need.
Any source delivery, further generation or candidate execution needs separate approval.
