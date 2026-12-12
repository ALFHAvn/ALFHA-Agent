# Single-process search correction: preparation and result

The subsequently approved invocation at 319dc3b completed one model request and
returned an unchanged replacement, rejected as a no-op. Authorization expired;
no retry, candidate execution or source application. See the result below. The
frozen command/plan are historical and consumed, not permission for another run.

Preparation record before that approval: no live model generation, candidate
execution, source application or new approval had occurred. The two previous
operator aborts remain preserved and expired, not counted as model outcomes.

## Minimal launch correction

The existing coding_review module now optionally verifies a pinned plan inline.
The verifier and CLI share one handle, interpreter, project root and Temp context.
No nested verifier script, second Python process or discovery of a new Temp
directory is required. Exact current confirmation and the existing one-use live
API remain mandatory. Planned preview does not ask for confirmation or construct
a transport. Legacy usage and the Qwen3 default are unchanged.

**32/32 focused tests passed**, including frozen-plan invariants. See
single_process_review_complete_tests.json/log under evaluations/runs. Tests reproduce the historical
nested-script import failure, exercise the supported module command, reject a
sandbox Temp mismatch, and cover wrong working root, source/template/plan/manifest
tampering, changed context/plan during confirmation, preview, one mock request,
expiration and cleanup. An initial fixture failed to forward plan options; the
fixture was corrected, without relaxing production verification. Earlier logs stay
preserved. No new full-suite result is claimed.

A real offline preview exited 0 with transport and confirmation explicitly blocked,
preserved inline verification, left source state unchanged and discarded staging.
Evidence: evaluations/runs/single_process_review_preparation.json and
single_process_review_preview.log. This is not a live correction result.

## Exact proposed attempt

Plan: evaluations/task_manager_search_single_process_plan.json.
SHA256: 66ad225406559083a84358cef2eb4c3206d63fa50cfff835e672d89a6f4a889f.
Task, normalized model request, sources, permissions and acceptance are unchanged
from the prior failed-context plan. Only launch verification and command binding
changed; no hand-authored repaired candidate was supplied.

- Exactly one qwen2.5-coder:3b-instruct-q4_K_M generation-only request, no retries.
- main.py SHA256: 1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4.
- storage.py SHA256: 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02.
- New edits limited to complete main.py main function, lines 8-41, in disposable
  staging. storage.py is read-only; no new files, imports or tests.
- Same strict region JSON, six-operation ceiling, bounded-direct settings,
  context8192/output4096, temperature0, think=false and HTTP180 timeout.
- Fresh generation readiness 4 GiB RAM/10 GiB commit, exact installed model,
  source/request and completion checks remain required. Stop on mandatory failure.
- No candidate execution, Docker jobs, source application or default-model change.

Historical command approved and run once from [local path redacted] (preserved
for evidence, not another invocation; the consumed plan now rejects changed command
bytes after the reporting fix):

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_failed_context_task.json --model qwen2.5-coder:3b-instruct-q4_K_M --plan evaluations/task_manager_search_single_process_plan.json --plan-sha256 66ad225406559083a84358cef2eb4c3206d63fa50cfff835e672d89a6f4a889f --generate --model-digest f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225
```

Without --generate and --model-digest, the same entry point previews only. The
printed current confirmation digest must still be inspected and entered exactly;
the plan cannot confirm itself or renew old authority. No helper command is needed.

After any approved attempt, preserve its exact report path (printed by this process),
response, diff, candidate hashes, applicability, every original static requirement,
latency, expiration and cleanup. Correct global option removal alone is not proof
of full task completion or functional correctness. Any candidate execution needs
another explicit review/approval. This would measure feedback-assisted correction
only, not independent first-attempt reliability or an isolated causal comparison.

## Approved live result — 2026-10-28

| Observation | Actual result |
| --- | --- |
| Requests / responses / retries | 1 / 1 / 0 |
| Response time | 15.516 s |
| Loading / prompt processing / generation | 9.527 / 0.748 / 5.047 s |
| Prompt / output tokens | 2,542 / 514 |
| Completion | done=true, stop; no thinking text; no truncation recorded |
| JSON / scope | Valid one-region proposal; correct authorized region ID |
| Budget | 1/6 operations charged |
| Edits / diff | Zero accepted edits; empty diff |
| Rejection | old_text must be nonempty and replacement must change it |
| Functional execution | Not performed; no final candidate produced |

The returned new_lines exactly equal the current selected function and the previous
failed response's replacement lines. Global --search remains at line 11 and the
list registration at line 15. The requested correction was not made. The unapplied
function parses/compiles without execution, but that does not turn a no-op into task
completion. Other behavior was merely copied, not independently implemented anew.

Inline plan verification passed through after_confirmation in the same process.
Resource/model/source/request and completion checks passed, as did staging
readiness. There is no recorded infrastructure or safety failure. This run reached
the model; the earlier two zero-request operator aborts remain separate. Why the
model repeated the code despite explicit feedback is unknown. Budget exhaustion,
invalid JSON, wrong region IDs and missing completion are not supported explanations.

Evidence under evaluations/runs/: search_single_process_live_result.json (SHA256
fcee65215e35b65306830370f4d4e33b85921ba2147f30a3845a57eef32fce14),
search_single_process_response.json, search_single_process_proposal.json,
search_single_process_proposed_region_unapplied.py.txt, search_single_process_diff.txt
and search_single_process_assessment.json. The exact command source used at 319dc3b
was retained before subsequent offline reporting changes. No applied full candidate
was reconstructed from rejected text.

One-use approval and transport expired, default generation stayed disabled, all six
original source states and the failed-context repository were unchanged, and Git
staging was empty. No Docker operation was performed; no fresh Docker verification
is claimed. No source files were applied or candidate programs/tests executed.

The CLI summary originally showed only generation.errors=[]; the saved report
correctly held the no-op staging error. A small offline fix now includes staging
errors in the summary and labels generation/staging errors separately. 34/34 focused
mocked/data tests passed, including no-op rejection visibility and rejection of this
consumed plan against changed command bytes. No new full-suite result is claimed.
Logs: search_single_process_post_tests.log/.json and post_readiness.json (each name
has the search_single_process_ prefix). Historical plan/source hashes were not
rewritten to match the later reporting fix.

Do not repeat the same Coder correction prompt or hand-repair another draft and
count it as model success. The next offline coding-quality review should examine
the whole-function copying behavior and task presentation, then select a bounded
change using existing tools. Another generation or functional job requires a
fresh reviewed scope and explicit approval. This result establishes neither model
correction ability nor general coding reliability.

## Model-only Qwen3 correction: preparation and result

The proposal below was subsequently approved and run once at e9e1140. It produced
an authorized edit but failed the original static task contract. Its authorization
expired; the command is historical evidence, not another permitted invocation.

Offline inspection confirmed that the selected 34-line/1,509-character function
appears twice: once within the 46-line main.py context, once in its function card.
The task text is 2,591 characters; the normalized request is 12,992 UTF-8 bytes.
These are byte/character measurements, not tokenizer estimates. The completed
Coder request used 2,542 prompt tokens with context8192 and 514 output tokens with
cap4096. There is no recorded truncation. Duplication is confirmed; that it caused
copying, or that shortening would improve correctness, is not established.

Rather than change model and presentation together or add another prompt profile,
prepare one request with the already supported default qwen3:4b. This is a specific
model-only comparison against the completed Coder no-op, not another same-Coder
retry. No production interface, model default or security policy changed.

New plan: evaluations/task_manager_search_qwen3_plan.json.
SHA256: 2523f48f57fbb19926bc0480f7d677828af374b552c4ed3a068f3dc4cb8623a9.
The API payload differs from the Coder plan only in model; template model identity
and command-source binding are updated explicitly. Task, failed-source context,
signature/ranges, permissions, acceptance, prompt messages, JSON schema, settings,
six-operation ceiling and timeout are unchanged. Backend model templates/token
counts may differ. One sample cannot establish a reliable ranking or causality.

Expected Qwen3 digest:
359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
This is a pinned expected identity, not a fresh readiness/residency claim.

13/13 focused data/inventory checks passed, including two new model-only invariants.
A real transport-blocked preview exited0, consumed/discarded its offline handle,
preserved the six original source states and failed-context repository and left
Git staging empty. Zero model requests or candidate executions occurred. Evidence:
evaluations/runs/search_noop_presentation_analysis.json, search_qwen3_preparation.json,
search_qwen3_preview.log, search_qwen3_tests.log/.json and test_readiness.json
(the last three names have the search_qwen3_ prefix). No new full-suite claim.

Proposed separate approval: exactly one Qwen3 generation-only request, no retry,
main.py whole main at lines8-41 in disposable staging; storage.py read-only.
Fresh 4 GiB RAM/10 GiB commit, exact installed digest, inline plan/source/request
and completion verification remain mandatory; stop on failure. No new files,
candidate execution/tests, Docker jobs or source application.

Historical single command approved and completed once, from the project root:

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/task_manager/search_failed_context_task.json --model qwen3:4b --plan evaluations/task_manager_search_qwen3_plan.json --plan-sha256 2523f48f57fbb19926bc0480f7d677828af374b552c4ed3a068f3dc4cb8623a9 --generate --model-digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7
```

Preserve response/proposal, actual edits, every static requirement, no-op/rejection
reasons, latency/token/completion metrics and candidate hashes if any. Expire the
one-use grant and verify source integrity/cleanup after completion or abort. Do not
execute the candidate or infer functional correctness from static acceptance.
Any success is feedback-assisted correction, not unaided implementation.

## Qwen3 approved result — 2026-10-28

| Metric | Qwen3 | Earlier matched Coder 3B |
| --- | --- | --- |
| Model requests / responses / retries | 1 / 1 / 0 | 1 / 1 / 0 |
| Response time | 17.157 s | 15.516 s |
| Loading / prompt / generation | 8.669 / 0.938 / 7.395 s | 9.527 / 0.748 / 5.047 s |
| Prompt / output tokens | 2,547 / 545 | 2,542 / 514 |
| Completion | done=true, stop, no thinking text | same |
| JSON / region authorization | valid | valid |
| Budget | 1/6 | 1/6 |
| Applied edits | 1 | 0 (no-op rejected) |
| Original static task completion | **failed** | **failed** |
| Functional execution | not performed | not performed |

Qwen3 retained every original main-body statement, including the root --search at
new line12 and list registration at line16. It inserted blank lines and copied the
module __main__ guard inside main at line45, while the real module guard outside
the selected function remained unchanged. The edit was in the permitted region,
parsed and compiled without execution, but did not correct the required behavior.
The extra guard's reachability was not established by runtime testing.

The signature, existing search/filter/output, add/complete/error statements,
read-only storage and code outside the selected range were preserved. These are
static observations of inherited code, not new functional passes. No root option
removal occurred. Structural ready_for_review is not task acceptance.

Retained main.py SHA256:
1552acb021eb0172ef6cfad400a185c8db9a2313d89bbe8f75c17d50628e4921.
storage.py remains
0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02.
Raw report evaluations/runs/search_qwen3_live_result.json SHA256:
b3c952ab7cd59c6bf1e3aba43db11374bcb1f1089f498f7d9b9ca946b675d324.
Exact response/proposal, both retained snapshots, diff, criteria assessment,
supplemental review and final integrity are preserved as search_qwen3_* artifacts
under evaluations/runs. Original raw evidence was not rewritten by later review.

All required inline/resource/model/source/request/completion/staging checks passed.
No infrastructure or security failure was recorded. One-use approval and transport
expired; default generation stayed disabled. All six original repository states
and the failed-context source were unchanged; staging was empty. No candidate
execution, source application, Docker job or automatic retry occurred. No fresh
Docker inventory/isolation result is claimed for this generation-only operation.

A small offline advisory was added to the existing Python review: a literal
__name__ == '__main__' guard nested in a function is now called out with its function
and line. It does not infer reachability, execute code, reject intentional constructs
or repair indentation. 77/77 focused tests passed, including three new guard cases
and existing checklist/plan/inventory checks. Logs: search_qwen3_post_tests.log/.json
and post_readiness.json under evaluations/runs. No new full-suite result is claimed.

This one matched pair does not justify a model ranking or default change. Both
models failed correction despite explicit feedback and the actual failed code as
input. Stop repeating the same full-function trial. Next review whether an existing
narrower selected-range edit can express the diagnosed correction while retaining
all original behavioral acceptance and source boundaries; no new tool framework or
live attempt is approved. A reviewer-localized repair must remain labelled assisted,
not independent full implementation. Never weaken acceptance to score these edits
as success or execute a visibly out-of-contract candidate merely for a score.
