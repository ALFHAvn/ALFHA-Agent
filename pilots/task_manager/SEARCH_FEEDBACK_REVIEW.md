# One bounded correction from no-op feedback

The single separately approved invocation at **bc01700** completed and failed the
original requirement. One applicable cosmetic edit was staged, but root `--search`
remained. Authorization/transport expired; no retry, execution or source application.
The scope/command below are consumed historical evidence, not permission for another
request. The original no-op run remains unchanged.

## Frozen request

Plan: `evaluations/task_manager_search_statement_feedback_plan.json`.
SHA256: `4b490fbfbfc1d8b38833c7aad874e404e3665d2ea0c1062cb14cfa56b7c8789e`.
Task: `pilots/task_manager/search_statement_feedback_task.json`.
Task SHA256: `63a57ca42580c421bbc4bc5160fe58c8aa9ae5ca1be81c7f13b868479508e3c5`.
Exact system/user messages, schema and options are in `template.normalized_payload`.
Fresh opaque IDs are normalized by the existing template verifier.

The **only model-request change** from the last trial is an appended user-task
feedback block. It includes the exact archived response, identifies that the
proposal copied its selected target, and presents `unchanged_region` feedback for
`main.py:11`. The diagnostic says no batch changes were applied, the correction
remains unimplemented, and an empty replacement is allowed only when the task
permits removing selected text. No corrected code or replacement is supplied.

The precise diagnostic was reproduced with the current pure resolver against
verified unchanged source, not retroactively added to the historical report.
Historical response/diagnostic IDs are labelled archived and invalid; only the
new `selected_regions` ID is usable. They cannot expand permissions or execute
operations. No arbitrary prose is parsed into edits.

Preserved report: `evaluations/runs/selected_statement_live_result.json`, SHA256
`015525d49fc80b0b61479cc93db7849ec63923aae87bca3e7c247e1afffa14a7`.
Full feedback, provenance and response-content hash are pinned in the new plan.

## Exact proposed scope

- Exactly **one fresh Qwen3 4B generation request**, no retries or follow-up calls.
  Same digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
- Same unchanged failed context: `workspace/task-manager-search-feedback-context`.
  `main.py` SHA256 `1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4`;
  `storage.py` SHA256 `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
- Read both files. Replace **only main.py line11**, the root `--search` registration,
  in isolated disposable staging. Storage, all surrounding source and other files
  stay read-only. Original functional requirements and exact acceptance are unchanged.
- Strict version3 region JSON, exact target, atomic validation, six-operation
  ceiling. Only one selected ID exists and it may be used once.
- Same selected-source presentation, system prompt, bounded-direct profile:
  `think=false`, temperature0, context8192, output4096, HTTP timeout180 seconds.
- Fresh generation readiness 4 GiB available RAM / 10 GiB commit headroom, model,
  source, template, completion and cleanup checks. Stop on unavailable/failed checks.
- No generated-code/test execution, Docker candidate jobs, source application,
  default-model change or security/threshold changes.

## Scoring and subsequent decision

Report **JSON/schema validity**, **actual applicability and accepted edits**,
**AST parsing and compilation without execution**, and **complete static task
acceptance** separately. A valid JSON response is not a correction. If no candidate
is staged, compilation is unperformed; do not fabricate one from the proposal.

The unchanged independent criteria require removal of the root registration,
preservation of the existing list registration/global `--file`/list `--pending`,
exact byte prefix/suffix, unchanged storage, and module AST equivalence after only
the intended statement removal. Preserve the complete function, command/error
branches and guard. All checks plus a real edit and cleanup must pass for static
completion. Functional correctness remains **untested**, never inferred from AST
or compilation. Original search/pending manifests remain hash-bound and unchanged.

If static completion succeeds, record a model-generated, reviewer-localized,
feedback-assisted correction, then consider separately authorized functional
validation before proposing normal-workflow integration. Do not claim independent
defect discovery or general reliability. If it fails, preserve the specific cause
and do not add another prompt trial automatically. One attempt can show whether
this particular correction benefited, not establish repeatable usefulness.

## Same-process launch after approval only

From `[local path redacted]`, use the single existing entry point:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_statement_feedback_task.json --model qwen3:4b --plan evaluations/task_manager_search_statement_feedback_plan.json --plan-sha256 4b490fbfbfc1d8b38833c7aad874e404e3665d2ea0c1062cb14cfa56b7c8789e --generate --model-digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7
```

The same PID/root/Temp context verifies plan/task/command/acceptance/source/request
before and after confirmation. Enter only the freshly displayed
`generate-one CURRENT_PAYLOAD_DIGEST`. No separate verifier script, temporary-path
discovery, saved approval or old confirmation digest. Approval expires at completion
or abort. Preserve response, hashes, staged candidate if any, diff, diagnostics,
timing/resource/completion evidence and final source/cleanup/expiration checks.

## Actual offline verification

25/25 focused data, resolver and mocked disposable-Git checks passed, including
fresh-ID correction, rejected archived IDs, same-context mismatch, no-op rejection,
atomicity, compilation-only reporting and one-use consumption. Trusted fixture
corrections are not model successes. No full-suite result is claimed.

A real same-process CLI preview exited0 with transport, dependency API and
confirmation blocked. Zero requests, zero edit budget used, original/context
source states and historical report unchanged, staging empty. Evidence is retained
under `evaluations/runs/statement_feedback_*`. No production/controller changes or
automatic correction workflow were needed; this packet reuses the existing gates.

## Actual approved result

One real Qwen3 request completed in **27.437 seconds**, with done=true/reason=stop,
2,598 prompt tokens and 134 output tokens. Ollama reported model loading11.4299s,
prompt processing13.8486s and generation1.8841s. There was no visible thinking text;
thinking-token count and time to first token were unavailable. No timeout or
mandatory completion/readiness/identity/source/context-verification failure occurred.

The model used valid strict JSON and the fresh authorized region ID. It changed
only the selected root registration, adding
`help='Search task titles case-insensitively (substring match)'`. The statement
still registers `--search` on the root parser at line11; the list registration at
line15 also remains. The model made an edit but did not satisfy list-only scope.

| Independent result | Outcome |
| --- | --- |
| JSON/schema validity | Passed |
| Authorized/applicable edit | Passed; one edit, budget1/6 |
| Python parsing | Both retained files passed |
| Compilation without execution | Both retained files passed |
| Correct statement placement | Failed; root registration remains |
| Byte prefix/suffix and storage preservation | Passed |
| Complete main and surrounding AST preservation | Passed outside selected statement |
| Expected AST after only required statement removal | Failed |
| Overall static task completion | **Failed** |
| Functional correctness | **Untested**; no execution authorized/performed |

Candidate main.py SHA256:
`a30a858a719ecfc18debcff336c82c279fe41880bbfcb62c450bfcbeff6ce68c`.
Storage remains `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
Exact native report SHA256:
`744e40a133ae1c67af55d91dca6a45759c4e6afdeab30814497ef8d07157a3f2`.

No rejected/unauthorized actions, invalid JSON, recovered calls or native tool calls
were observed (this interface uses a structured response). Existing CLI-scope review
correctly still flags the root+list registration and provides a semantic correction
hint. Historical ready_for_review/compilation flags are not task acceptance.

The previous no-op yielded no candidate. This feedback response yielded an
applicable, compilable cosmetic change but still no task correction. The observations
do not establish the model's reasoning, causal benefit or repeatable usefulness.
**Do not integrate automatic feedback correction on this evidence.** Do not execute
this visibly noncompliant candidate or start another same-task trial automatically.
Next offline work should use the existing semantic CLI-scope diagnosis rather than
treating changed text alone as progress toward the requirement. Any new live request
or candidate execution still needs separately reviewed scope and approval.

Authorization and transport expired, default live generation remained disabled,
client cleanup completed, protected original/context source states matched frozen
snapshots, and host staging was empty. No source application, security-policy change
or Docker activity occurred; no fresh Docker-inventory/isolation claim is made.
26/26 focused post-run tests passed after resource readiness passed, including a
trusted cosmetic-edit regression that compiles but fails the semantic statement
contract. No model code/tests were executed and no new full-suite result is claimed.

Complete evidence is retained under `evaluations/runs/statement_feedback_*`:
consumed.json, live_console.log, exact live_result.json, request.json, response.json,
response_content.txt, proposal.json, main.py.txt, storage.py.txt, diff.txt,
assessment.json, post_readiness.json and post_tests.log/.json. Snapshots are exact
retained candidate data; original no-op response, source, plan and acceptance remain
unchanged. No candidate was repaired or rescored.

## Semantic-scope successor: completed and failed

The separately approved single invocation at **0e40513** completed and again
produced the same cosmetic candidate. The original task failed; approval and
transport expired, without retry, execution or source application. The packet and
command below are consumed evidence, not permission for another request. The
question was whether specific root/list feedback could yield a semantic correction.
Stop similar same-task prompt trials following this repeated failure.

Plan: `evaluations/task_manager_search_semantic_feedback_plan.json`.
SHA256: `2727ad95446400164cf45c57489afb642fe8be80ffe302ba6c9e144a706240e6`.
Task: `pilots/task_manager/search_semantic_feedback_task.json`, SHA256
`3bff8a02fa718d77f00b9e42f352ae03c26856dcc9b045528fd8a84eb18c1592`.
Exact two-message request/schema/settings are frozen in `template.normalized_payload`.

The user task appends the preserved cosmetic response and the existing explicit
CLI-scope diagnostic: root `parser` registers --search at line11, while `list_parser`
registers it at line15. The requirement is list-only; the diagnosis identifies the
root registration to review removing and the list registration to preserve.
It explicitly explains why adding help text did not correct the requirement.
No corrected replacement, source repair or implementation is supplied.

The cosmetic candidate was never applied. Source remains the original failed
context, main.py `1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4`,
storage.py `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.
The archived response and its stale region ID are context only; current selected
source contains no added help keyword. Only **main.py line11** can change in
disposable staging. Both files may be read, storage stays read-only. Source state,
independent acceptance, original requirements, model/system prompt, schema, six-op
ceiling, bounded-direct settings, HTTP180 timeout and 4 GiB/10 GiB readiness stay
unchanged. Exactly one fresh generation request is proposed, no retries or loop.
No candidate execution/tests, source application, policy or default-model changes.

Only user-task feedback differs from the original selected-source request. Against
the later no-op-feedback trial, both the archived response and diagnostic differ;
this is not a single-variable causal comparison. Success would be a reviewer-
directed semantic repair, not independent defect discovery or general reliability.
Score JSON validity, actual applicability, compilation and full static acceptance
separately. Functional correctness remains untested without separate authorization.

Reviewed command used once from `[local path redacted]` (consumed; do not rerun):

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_semantic_feedback_task.json --model qwen3:4b --plan evaluations/task_manager_search_semantic_feedback_plan.json --plan-sha256 2727ad95446400164cf45c57489afb642fe8be80ffe302ba6c9e144a706240e6 --generate --model-digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7
```

Use only that invocation's fresh exact confirmation. The existing same-process
root/PID/Temp verifier, source/template/identity/completion gates and one-use expiry
apply; no separate verifier, Temp discovery or old confirmation. Stop on failure.
Preserve complete evidence and verify unchanged sources/cleanup after any outcome.

27/27 focused data/mock-Git/review/inventory tests passed. Existing mocks were
reused for one-use correction and stale-ID rejection; trusted fixtures are not model
successes. Real preview exited0 with transport, API and confirmation blocked: zero
requests, zero budget use, sources and historical evidence unchanged, staging empty.
Evidence: `evaluations/runs/search_semantic_*`. No production/controller changes or
new execution infrastructure were needed. Preparation granted no authorization;
the subsequently approved invocation is consumed as recorded below.

### Actual semantic-scope outcome

Exactly one real model request completed in **13.265 seconds**, done=true/stop,
with 2,788 prompt tokens and 128 generated tokens. Ollama reported loading10.1730s,
prompt processing1.0542s and generation1.8063s. No visible thinking text; thinking
token count and time to first token unavailable. No timeout, mandatory readiness,
model/source/request/completion or execution-context verification failure occurred.

The model used the fresh region ID and produced valid applicable JSON, but its
replacement lines exactly matched the previous help-text-only response. Candidate
files are byte-identical to that previous failed candidate, including main hash
`a30a858a719ecfc18debcff336c82c279fe41880bbfcb62c450bfcbeff6ce68c`.
The raw JSON response differs in its fresh region ID; this is not an identical
whole-response replay. Neither model reasoning nor an explanation for repeating
the archived edit is established by the available evidence.

One authorized edit, budget1/6, no rejected or unauthorized actions, invalid JSON,
recovered calls or native tool calls. Both retained Python files parse/compile.
Root --search remains at line11 and list --search at line15. Exact byte prefix/
suffix, storage and surrounding function/module are preserved, but expected AST
after required root-statement removal does not match. **Static task completion
failed.** Functional correctness is untested; no candidate code/tests ran.
The existing explicit semantic summary reports revision required/exit2.

Authorization/transport expired, client closed, default live generation stayed
disabled, original/context states matched frozen snapshots, host staging empty,
policies unchanged. No Docker operation or fresh Docker-inventory claim.
28/28 focused post-run tests passed after readiness passed, including trusted empty
replacement, semantic conflict, frozen plan, one-use and context protections. This
is not a full-suite or functional test result. No production/controller changes.

Complete evidence: `evaluations/runs/search_semantic_*` consumed.json,
live_console.log, exact live_result.json, request.json, response.json,
response_content.txt, proposal.json, main.py.txt, storage.py.txt, diff.txt,
assessment.json, comparison.json, review_summary.txt, post_readiness.json and
post_tests.log/.json. Exact native report SHA256:
`a5cae3e0f7954441414c78a7a67e75d1555489fcae88f356c659beb8e7cd09c7`.
Historical evidence/candidates remain unchanged; no candidate was repaired.

Decision: **do not integrate automatic correction, run this candidate or prepare
another same-task prompt trial**. Specific feedback did not produce completion in
this sample. Before considering a different experiment, review task/model/interface
feasibility offline, including saved schema/SDK representation of empty region
replacement. Host mocks establish that empty replacements work; they do not verify
Ollama's constrained decoder behavior. No new generation or execution is authorized.

### Offline empty-replacement investigation

The saved request places minItems1 on `changes`, not on `new_lines`. Replacement
arrays have no positive minimum; the prompt explicitly describes empty replacement.
Installed Ollama Python SDK0.6.3 passes the format schema through ChatRequest JSON
serialization unchanged. Mock HTTP captured that exact schema and returned trusted
empty replacements through the real SDK/response validator/isolated staging path.
Both `[]` and `[""]` join to empty text under the existing LF rules and were accepted
without source mutation. They remove selected text, not a file; no normalization
or representation conversion was added. The SDK adds an empty `tools: []` field;
that is not a replacement-array minimum or evidence of a generation failure.

44/44 focused tests passed after readiness checks. The initial 44-test run had one
test-expectation failure because it assumed the SDK added no fields; its logs remain
preserved. The corrected expectation explicitly permits the observed empty tools
field while requiring the exact unchanged format schema. Production code, prompts,
schema and permissions were not modified. No model/server request or candidate
execution occurred. Evidence: evaluations/runs/empty_replacement_sdk_* including
evidence.json, initial tests.log/.json and verified_tests.log/.json.

This rules out an empty-replacement ban in the inspected SDK/host path, **not** a
server grammar/decoder issue. The running server's schema-to-grammar behavior was
not exercised, and model reasoning is unavailable. Do not turn that uncertainty
into a passing check or claim a root cause. No new generation plan follows from
this inspection. Keep same-task trials stopped; use these findings when choosing
a genuinely different capability question rather than adding repair infrastructure.
