# Shipment-summary bounded correction: completed, static failure

## Question
Can Qwen3 independently produce a complete implementation after exact feedback
about the prior missing function declaration and uninitialized accumulators?
A model checklist or compilation alone cannot establish success.

## Frozen scope
- Exactly one qwen3:4b generation-only request. No automatic correction loop,
  corrective second dispatch, fallback or retry.
- Same original shipment.py stub and README, same protected projects, same
  acceptance.json and ten fixed vectors, same full-function selection lines1ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“2.
- Only shipment.py may change, only that region, in disposable isolated staging.
  README read-only; no tests/new files/deletions or source application.
- Existing function-focused-v1 presentation plus the same untrusted checklist.
  Bounded-direct think=false, num_predict4096, num_ctx8192, temperature0,
  HTTP timeout180 seconds, six-operation ceiling; no model default change.
- Mandatory existing4GiB RAM/10GiB commit readiness, source/model identity and
  same-context one-use confirmation gates remain. Failed checks abort, no retry.

## Exact request and evidence
feedback_task.json contains the original task description verbatim followed by a
fixed feedback suffix. feedback_basis.json records that suffix, the source-derived
diagnostic, original report SHA and candidate SHA. The candidate/report are retained
unchanged in ignored evaluations/runs; neither faulty code nor expired region IDs
are copied into model context as a solution template.

The feedback says the prior six-line replacement removed the complete declaration,
failed parse/compilation, and incremented all three names without initialization.
The correction must contain the whole module-level function, initialization before
updates, all original computations, and explicit returned values for edge cases.
No host-authored implementation or hidden expected-result vectors are supplied.

The exact system/user messages, schema, settings and source identities are frozen
in evaluations/shipment_summary_feedback_plan.json under template.normalized_payload.
Plan SHA256: c4ae670071d27c977e282dad6a69d2040aefbcd5ffd2a125346a465eb8a61023
Fresh IDs are permitted only through the existing verified template normalization.
feedback_basis_sha256 is provenance data, not an additional grant or new gate;
the exact feedback itself is protected by task and normalized request hashes.

## Independent evaluation and closure
Record exact output, checklist, response/completion/timing metadata, operations,
rejections, source snapshots, candidate hash, combined diff and cleanup evidence.
Assess separately: strict JSON, edit applicability, AST, non-executing compilation,
restricted policy, and each original requirement. Review initialization, filtering,
batch count, accepted-unit sum, weighted sum, exact return keys, zeros and absence
of unauthorized additions. Mark unknown semantics as unknown; do not infer that
all requirements passed from text patterns. Functional correctness remains NOT RUN.
No candidate execution or Docker binding is part of this approval request.

Stop on any mandatory failure. Expire authorization on completion/abort and
preserve original failed response/source/evidence. Do not wrap, dedent, initialize
or otherwise repair a failed response into a claimed model success. A passing
static correction would justify separately reviewing narrow Docker validation;
a failed correction calls for reassessing task presentation, not another loop.

## Offline preparation
Frozen plan passed the existing same-context verifier without transport. A mocked
real-Git test confirms authorization/range/acceptance are unchanged and current
context remains the stub; related tests cover complete-function staging and the
exact historical failure. Tests never invoke candidate code.

Final focused result: **61/61 passed**. Full suite not run. No live request,
candidate execution, source application or Docker job ran. Isolated Git staging
was empty after preparation; original pilot sources and prior evidence unchanged.

## Actual approved result from 0d8e14c

Exactly one request completed in18.734s, valid JSON and one applicable authorized
region edit, no rejected operations, budget1/6. Resources, model identity, source
and completion checks passed. Ollama reported done=true/reason=stop, prompt1305,
output630tokens, thinking characters0, load9.8169432s, prompt0.546575s,
generation8.194450999s. First-token latency unavailable; no truncation/timeout.

The response restored the complete declaration and initialized all three counters
before the loop. It included guarded batch/unit/weighted updates, then returned a
multiline dictionary WITHOUT commas separating entries. Parsing and non-executing
compilation failed at line15. This is a coding/syntax failure, not an isolation or
transport failure. Static requirement completeness failed; zero of ten functional
vectors executed. The declaration/initialization corrections are observable, but
one response cannot establish causal/repeatable feedback reliability.

Candidate SHA256:
3baecbc26bcc257f614900c791d5e137b6fbe1a9749384aa979f3ac43c918854
Native report SHA256:
5094cab342174e4dc48e5d50d2cf04c158da5b2574751253955fea778e428815

Preserved evidence under evaluations/runs/shipment_summary_feedback_* includes
live_result.json, native_report.json, live_console.log, live_consumed.json,
response.json.txt, candidate_shipment.py.txt, combined.diff,
independent_assessment.json and review.txt. Earlier evidence remains untouched.

Authorization expired, transport closed/expired, sources verified unchanged,
temporary Git staging empty. No candidate invocation, Docker jobs, source application,
retry or hand repair. Execution remains disabled. No regression suite rerun for
these report-only changes; latest preparation61/61 remains the actual test result.

Stop shipment generation trials for now. Existing parsing/compilation correctly
blocks the invalid result; no security or transport change is warranted. The next
safe work is offline review of coding presentation/model-output quality using
preserved responses. Do not add a second feedback request or execute a manually
fixed candidate as independent model success. Further experiments require fresh
explicit approval and a concrete new question, not a repeated correction loop.

## Offline review correction: avoid misleading scaffold feedback

Inspection of the saved review exposed a reporting defect: when replacement
parsing failed, the whole-function advisory inferred that the definition was
missing despite the exact original declaration being present at column zero.
For an invalid replacement whose leading declaration exactly matches the saved
baseline declaration, shape comparison now reports unavailable structure rather
than inventing a missing-definition warning. It does not assume equivalent APIs
for altered declarations or establish validity from a matching first line.

Parsing errors now record columns/end positions and up to three nearby source
lines (240 characters each, truncation explicit) from the already size/hash-checked
snapshot. The compact summary JSON-escapes this context. Parser locations can
point after the actual defect; no missing-comma repair or other transformation is
inferred. Original parse/compile failures and no-correctness status are preserved.
Applied to the retained shipment failure, the summary exposes lines14–16 and no
longer incorrectly requests a function declaration.

115/115 focused review/checklist/acceptance/inventory tests passed after resource
readiness passed. Full suite not run. Positive/negative coverage includes valid
but incorrect functions, exact historical body-fragment and dictionary failures,
unsafe terminal characters, bounded context and mismatched snapshot hashes.
Derived views: evaluations/runs/shipment_summary_feedback_syntax_review.txt and
shipment_summary_feedback_syntax_notes.json. Native report/candidate bytes remain
unchanged. No live generation, execution, Docker or source application occurred.
No further same-task trial is prepared or authorized.
