# Shipment summary: fresh generation failed whole-function completeness

## Question and attribution
Can Qwen3 implement a complete new numeric aggregation function with three distinct
computations and edge cases, rather than merely produce an applicable edit?
This task has not appeared in retained ALFHA trials. Pretraining familiarity is unknown.
The Word Counter delivery and its evidence remain untouched; it was a familiar,
owner-localized supervised repair, not general reliability.

## Exact request and scope
The full user request is task.json. The exact system message, user message, JSON
schema and generation settings are frozen in evaluations/shipment_summary_plan.json
under template.normalized_payload. Fresh region IDs are substituted only by the
existing same-context verifier; the selected bytes/range may not change.

- One qwen3:4b request; bounded-direct, think=false, cap4096, context8192,
  temperature0, HTTP timeout180 seconds. No corrective request or retry.
- Existing function-focused-v1 presentation and opt-in implementation checklist.
  Checklist is an untrusted claim, never acceptance evidence.
- Only shipment.py lines1ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ2: replace the complete summarize_shipments(records)
  function. README.md is read-only. No new/deleted files or source application.
- Strict region JSON/line arrays, atomic staging, six-operation ceiling.
- Existing coding_review single-process verification/confirmation, source pins,
  exact model identity, workload exclusion and generation readiness4GiB/10GiB.
- No execution of candidate Python or tests. Preserve exact response, proposed
  checklist, accepted/rejected edits, candidate SHA, diff, timing and diagnostics.
  Discard staging and verify protected sources, including delivered Word Counter.

## Independent acceptance (fixed before generation)
1. Preserve exact signature; only this function, no imports, helpers, printing,
   I/O or extra module statements. Explicitly return the required dictionary.
2. Count accepted batches, including accepted zero-unit records.
3. Sum units for accepted records only.
4. Sum units multiplied by each record's unit_weight for accepted records only.
5. Empty/all-rejected produce all three integer zeros; handle zero weights and
   duplicate records correctly. Do not deduplicate or sort input.
6. Exactly three integer-valued keys; preserve input and nested metadata; allocate
   a fresh result dictionary on each call.

All ten exact args/expected dictionaries are in acceptance.json: empty, rejected,
single, weighted, mixed, zero_units, zero_weight, duplicates, metadata and large.
Model context gets the behavior, not host grading data. Static review records each
requirement as supported/failed/unknown and separately records parse, compilation,
policy, applicability and source preservation. It must never label full correctness
from AST keywords or the model checklist. Missing return/computation or unauthorized
statements fail review even if compilation succeeds. Functional results are
NOT RUN until separately authorized; full task success requires all fixed vectors,
input preservation and same-namespace result-identity checks.

## Execution boundary and next decision
The arithmetic/dictionary contract is expressible in the existing restricted
Python subset (verified only using trusted mocked source). The Docker worker's
fixed task registry does NOT yet recognize this function. No registry or security
policy was changed in preparation. After a useful preserved candidate exists,
review the smallest exact-candidate binding to the existing worker and paired
freshness check; request separate approval before any candidate execution.
Do not route an unknown task through another task ID or treat policy acceptance
as execution permission. Existing Docker resource/isolation requirements remain.

If this attempt is incomplete, diagnose the exact missing requirement before
requesting another experiment. Do not repair it by hand and count model success.
This is a single capability observation, not a reliability rate or prompt comparison.

## Frozen identity
Plan SHA256: b8ccba556de9d1589859d119b327b37c6c69996bb3dcc4e1c01deb4ec426a6cd

## Preparation validation
Two new mocked real-Git checks passed: authorized full-function staging/source
preservation/cleanup, and exact presentation/checklist scope. They also demonstrate
that missing-return code can pass static policy and that extra printing is rejected.
No mock implementation was executed. Focused suite result is recorded below.

Focused validation: **31/31 tests passed** (test_region_request and
 test_regression_check); the full regression suite was not run. Frozen plan passed
coding_review's existing same-context verifier without invoking transport. An
initial overlapping verification was rejected by the workload guard while tests
were active; serialized verification passed afterward. Controls were unchanged.

## Approved attempt from b0872a3: infrastructure abort

The one-use approved invocation stopped before generation: available RAM3.15GiB
was below the unchanged generation requirement4GiB. Commit headroom18.42GiB
passed10GiB. Failure domain: infrastructure_resource; this is not a model coding
failure. Zero model requests, zero operations/edits, no candidate and no functional
result. Model identity/transport were not reached; do not claim their readiness.
No retry occurred. Authorization expired, source snapshots matched afterward,
and temporary Git staging was empty. No candidate code, tests or Docker jobs ran.
The earlier31/31 preparation tests remain the latest test result; no new tests
were run for this documentation-only closure.

Complete failure evidence is retained in evaluations/runs/shipment_summary_live_result.json,
shipment_summary_native_report.json, shipment_summary_live_console.log and
shipment_summary_live_consumed.json. Frozen plan/acceptance data are unchanged.
A future request requires fresh explicit approval and passing resource checks.

## Fresh approved invocation from 5cb0e01: incomplete candidate

One fresh request (no retry) passed resource/source/model checks and completed in
17.750s: load9.520559s, prompt0.465931s/1047tokens, generation7.595353s/585tokens,
done=true/reason=stop, zero reported thinking characters. First-token time was not
observable. No truncation/timeout was reported. Budget1/6; one authorized applicable
edit, no rejected operation. This was not an infrastructure failure.

Strict JSON and line-array validation passed, but Qwen3 replaced the WHOLE selected
function with six body-only lines. It omitted def summarize_shipments(records):
and initialization of all three accumulators. AST parsing and non-executing Python
compilation both failed with IndentationError at line1. Filtering, increments,
weighted multiplication and return dictionary appear textually but do not form a
complete implementation; none of the ten functional vectors ran. Checklist claims
are not acceptance. Do not silently wrap/initialize this code or count a repaired
hand-authored version as model success. No task correctness claim is supported.

Candidate SHA256:
0d5ffdea175ebc25c9712d5b3f9eb1d7f763df2a10df7c60c89456feefcc137b

Evidence: evaluations/runs/shipment_summary_fresh_live_result.json,
shipment_summary_fresh_native_report.json, shipment_summary_fresh_live_console.log,
shipment_summary_fresh_response.json.txt, shipment_summary_fresh_combined.diff,
shipment_summary_fresh_candidate_shipment.py.txt and
shipment_summary_fresh_independent_assessment.json. Earlier resource-abort evidence
remains unchanged. Authorization expired; source snapshots verified unchanged,
isolated Git staging empty. No model-generated code or tests executed, no source
application, no Docker jobs, no automatic retry. No new regression run for this
report-only closure; latest preparation suite remains31/31.

Next offline priority: reuse exact source-region diagnostics to distinguish
whole-function scaffold loss from computation completeness; do not add Docker
bindings for this invalid candidate or assume a checklist fixes model reasoning.
Any further live feedback request requires separate approval and a fixed scope.

## Offline follow-up: actionable whole-function review

The existing hash/region-consistency diagnostic already identified body fragments.
It now includes the source-derived expected_declaration and explicit complete-function
scope; the compact review summary displays the declaration before truncating the
longer explanation. It asks for required initialization/return paths without
constructing a solution, wrapping, dedenting or changing acceptance requirements.
A valid function returning {} still receives no correctness endorsement.

Applied read-only to the preserved failure, the note identifies shipment.py1–2 and
expected declaration def summarize_shipments(records):. Derived inspection files
are evaluations/runs/shipment_summary_scope_review.txt and
shipment_summary_scope_notes.json; original report/candidate/plan unchanged.

Validation: initial focused run57/58 (compact summary omitted the new declaration),
then58/58 after the presentation fix; a separate55/55 review-checklist/acceptance
checks passed. Total final focused coverage113/113. No full regression run, live
request, candidate invocation, source application, Docker job or security change.
This improves feedback visibility, not measured model coding performance.

Next decision: a single bounded feedback request may test whether the model can
supply the complete function and initialize accumulators after this precise note.
Prepare/freeze that request before seeking fresh approval; do not start a correction
loop or reuse the prior consumed authorization. Functional execution stays blocked.
