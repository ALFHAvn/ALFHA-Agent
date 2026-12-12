# Localized word-counter repair: six functional cases passed

The separately approved Docker run from **ce4c86f** passed all six fixed cases
after all eleven fresh isolation probes passed. The tested source was subsequently
applied under one separate supervised approval; see APPLICATION_REVIEW.md.
Execution authorization expired and default execution remains disabled.

The single approved request from **237a968** completed in 5.703 seconds and staged
the intended one-line accumulation update. Independent static review passed.
Functional checks had not run at that generation-only stage; the later six-vector
Docker run and application are recorded above and below.
Generation authorization expired. The preparation below is consumed scope, not
permission to repeat a request.

This task aims to complete a small repair through the existing review/validation
workflow, without another stats correction prompt or new execution infrastructure.
It reuses the previously exercised count_words fixture. It is **not an unfamiliar
task, an independently discovered defect, or evidence of general model reliability**.
The owner has already localized the faulty assignment. Stats remains incomplete.

## Fixed task and scope

The trusted baseline splits text on whitespace, initializes a count dictionary and
returns it, but resets every encountered token to one. Change only count_words.py
line4 so repeated tokens accumulate, including their first occurrence. Tokens stay
case-sensitive; punctuation stays part of tokens. Empty/whitespace-only input stays
an empty dictionary. Preserve signature, initialization, split, loop, return and
README. One correctly indented assignment to counts[word] is required; no additional
statements, functions, imports, output or tests. No previous model proposal is
supplied as a copy template; current faulty source is necessary task context.

Exact task: task.json (local archive). Independent criteria: [acceptance.json](acceptance.json).
The six original count_words vectors cover empty/whitespace, repeated tokens,
case sensitivity, tabs/newlines and punctuation. They are copied unchanged from the
canonical manifest, whose hash is pinned. Existing functional cases are untouched.
Valid JSON, applicability, parsing/compilation and functional correctness remain
separate outcomes; a changed assignment is not itself complete-task success.

Source: workspace/word-counter-pilot, initial commit
`e33232d951f850ce04e73ccef2cbc47b52206dae`. Baseline is a trusted LF copy of
evaluations/functional_cases/count_words.py, not a hand-authored solution. It is not
claimed correct or executed in preparation. Existing projects and evidence remain
unchanged; this local frozen source is review-only.

## Existing validation reused

FunctionalHarness already supports task ID count_words and its six fixed vectors.
A trusted mock correction passes its existing AST policy and constructs an input-only
worker request without expected answers. No registry, worker, allowed method,
filesystem permission or execution profile was added. Real Docker verification is
still mandatory before any separately approved candidate run.

The blocked-transport CLI preview passed with zero model/API requests. Mock staging
preserved every byte outside the assignment and README, used one operation and
discarded staging. Unchanged text and embedded-newline entries were rejected with
source intact. **25/25 focused tests passed** after readiness passed; full suite not
run. An initial test-only error came from committing identical fixture bytes twice;
allowing an empty checkpoint in that disposable test fixed setup. No user Git
configuration, existing history or validator behavior changed.

Evidence: evaluations/runs/word_counter_preparation.json and word_counter_preview.log.
Mocks and policy acceptance are not model/functional success. No candidate code,
model generation or Docker jobs/probes executed in preparation.

## Proposed approval scope

Exactly one Qwen3 4B generation-only request using the existing strict v3 region
interface, selected-source presentation and six-operation ceiling. Only the single
assignment region may change in disposable staging; README is read-only.

Model identity:
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
Bounded-direct: think=false, output cap4096, context8192, temperature0 and HTTP
timeout180 seconds. Fresh same-process root/PID/Temp, source/model/request verification,
confirmation and 4 GiB RAM / 10 GiB commit checks remain mandatory. No retry,
automatic correction, repair, source application, generated-code/test execution,
model/default change or permission expansion.

Frozen plan: evaluations/word_counter_plan.json, SHA-256
`adfd6a79a60f3367331eb04fca21ccbdc3c557579ab804a11fd4606bb95f997e`.
Exact messages/schema/settings and source/acceptance identities are retained there;
all authorization flags are false. The existing coding_review same-process entry
point is the only launch path. Proposed arguments are saved in preparation evidence.

If generation produces a valid candidate, independently inspect the one assignment
and preserve exact code/diff/hashes. Only then request separate approval for one
Docker-only job using the existing six-vector contract, fresh eleven probes and
unchanged limits. Source delivery would be another explicit decision. No such
execution or application is approved by this preparation.

The one generation-only approval has been consumed; no new generation is authorized.

## Actual generation and independent review

Exactly one Qwen3 request returned in **5.703 seconds**, done=true/reason=stop.
Ollama reported 910 prompt tokens, 117 output tokens, load3.678s, prompt0.377s,
generation1.490s and no thinking content. No truncation was reported; first-token
timing is unavailable for the fixed non-streaming request.

The sole authorized assignment changed from resetting a token count to reading
its existing count (zero for first occurrence) and adding one. It remained inside
the existing loop. Signature, initialization, whitespace tokenization, return and
README were unchanged. Exactly one assignment and one region changed; budget **1/6**.
Parsing/compilation without execution and the existing AST policy passed. Static
inspection is consistent with case-sensitive punctuation-preserving counting; it
does not substitute for executing the independently expected vectors.

Exact retained candidate: evaluations/runs/word_counter_candidate_count_words.py.txt,
SHA-256 `2fcd91cee41954c8658015ab0a2b1fbac104a93dc9bac9f036d7cd0795e295e4`.
Native report: word_counter_native_report.json, SHA-256
`5f1d09c0a74174e5d91f130114d3c86473c206cc6ed12f07201421c699bb52ff`.
Response, snapshots, diff and independent findings are retained under evaluations/runs/
as word_counter_live_result.json, word_counter_response_content.json.txt,
word_counter_combined.diff and word_counter_independent_assessment.json.

Generation/source/model/request verification passed, no infrastructure/security
failure was recorded, and no retry occurred. Authorization and native transport
expired. Original source still contains the bug, protected projects are unchanged
and staging is empty. No candidate code/tests, Docker jobs or probes ran. Default
model and all security controls remain unchanged. This is owner-localized repair
on familiar test data, not a general coding-reliability result. The source was still
unapplied at that stage; subsequent delivery is documented in APPLICATION_REVIEW.md.
Post-run resource readiness and **25/25 focused offline regressions passed**; the
full suite was not run. Evidence: word_counter_post_readiness.json and
word_counter_post_regression.json.

## Separate proposed functional scope

Exactly **one Docker-only job and six fixed calls**, using the already registered
count_words task and the exact retained source above. The original manifest/vector
hash and existing grading/transport/security source hashes are bound in
evaluations/runs/word_counter_execution_review.json, SHA-256
`69786d23105a041108271243e7cde4c1394fe4b7ff14814b337c1d879272300e`.
All packet authorization fields remain false. No new task, method, import, execution
profile or worker implementation is introduced.

Before execution: fresh Docker-host 2 GiB RAM/4 GiB commit readiness, pinned image,
definitive inventory and all eleven mandatory fresh isolation probes, stopping on
any failure. Use existing FunctionalHarness and strict runtime/container/cleanup
evidence checks. Native transport owns the workload lock; do not nest acquisition.
Preserve existing UID65534/no-network/read-only/no-host-mount/cap/seccomp and CPU1/
memory256MiB/PID16/wall2s/tmpfs1MiB/output64KiB limits. Expected answers remain on
the host; the worker receives only fixed inputs. Missing/inconsistent evidence
fails closed without retry and must be preserved.

The unchanged trusted bootstrap is built in the approved process and its actual
hash recorded; policy-set repr order may vary between processes. Scope is bound
by exact candidate/manifest/profile/security-source hashes, not relaxed or missing
evidence. No saved packet permits execution by itself. No Docker availability or
isolation check has been performed in this generation-only phase.

That single Docker approval has now been consumed. No further execution is
authorized. Source delivery is still separate.

## Actual functional execution

Exactly one worker dispatch/job invoked the exact preserved candidate for six
vectors. All **6/6 passed**, with exact dictionary types/values and unchanged input:

| Case | Observed result |
| --- | --- |
| Empty input | {} |
| Whitespace only | {} |
| Repeated red/blue tokens | red=2, blue=1 |
| Case sensitivity | Hi=2, hi=1 |
| Tabs/newlines | a=2, b=1 |
| Punctuation | go!=2, go=1 |

All **11/11 fresh mandatory probes passed**: calculation, wall timeout, network and
host-file denial, memory/CPU/process limits, read-only non-root, output limit,
unsafe-configuration rejection and cleanup. Before/after runtime identity and
strict existing transport/container/cleanup evidence passed. Worker duration was
about 0.453 seconds, exit0, with no recorded runtime error, timeout, truncated
output, incomplete I/O or security anomaly. No retry or model request occurred.

Complete evidence: evaluations/runs/word_counter_functional_result.json, SHA-256
`f79e9368fd1ac224be43c92b57cfbebb344f2494be4b5168d508de66d4a9126a`.
It retains per-vector observations, raw worker results, program hash, all probe
evidence, readiness, verification and cleanup. Authorization expired, default
execution remained blocked, final Docker inventory was definitively empty, sources
unchanged and staging empty. Post-run readiness passed and **25/25 focused offline
regressions passed**; full suite not run. See word_counter_functional_post_*.json.

This verifies the owner-localized Qwen3 repair on six familiar cases, not general
coding reliability or independent defect discovery. The exact tested file was later
delivered under a separate approval: [application closure](APPLICATION_REVIEW.md).
No additional execution or application permission follows from these results.
