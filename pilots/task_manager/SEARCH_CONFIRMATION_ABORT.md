# Search request: confirmation rejected before generation

The separately approved CLI invocation at 450c4a8 ended before a model request.
It was not restarted or retried. This is an operator confirmation failure, not
a model coding failure or functional score.

## Confirmed cause

The full preview was printed in a narrow Windows terminal with wrapped hashes.
The operator (Codex) copied an extra character into the expected template hash,
so a read-only verification assertion failed. The operator then incorrectly
continued instead of stopping and entered a payload hash with an extra character.
The unchanged one-use API rejected it with:

`Require exact current request digest; saved/offline approval is insufficient`

Independent comparison of the saved actual template hash against the frozen plan
confirmed that the underlying template was correct. The CLI did not corrupt or
repair hashes. The operator's transcription and continuation caused the rejection;
no isolation requirement or confirmation check was bypassed. Machine verification
failure must stop a dependent confirmation step, even when display seems plausible.

## Actual outcome and evidence

- One CLI invocation, **zero model requests/responses**, zero edits, empty diff.
- No candidate exists; no AST/functionality score or latency/token claim.
- Confirmation failed before generation resource/model preflight; their readiness
  is not established by this invocation. Offline source/preparation checks occurred.
- Authorization expired, handle consumed and staging discarded. Original projects
  and the clean search copy match their snapshots, including the original dirty
  main.py state. No candidate execution, Docker job or source application.

Raw report: evaluations/runs/task_manager_search_confirmation_failure_raw.json,
SHA256 `38989edd4f63e5cf277f41a57d72b9083989c9952a365d896521ab479912176e`.
Detailed operator/error evidence: task_manager_search_confirmation_failure.json
in the same directory. It retains entered/actual hashes and a reconstructed preview
object that matches the recorded prepared-payload hash. This reconstruction is
explicitly data only: no HTTP request was sent and it grants no resume authority.

## Offline display improvement

The practical command now prints its exact payload hash on a standalone 64-character
line and starts confirmation input on a new line. It captures that hash before the
one-use API is consumed. No trimming, auto-correction, automatic confirmation or
grant reuse was introduced; region_generation.py and transport remain unchanged.
This reduces transcription risk, not a proof of better model or terminal reliability.

**27/27 focused offline checks passed**, covering mocked command behavior, strict
confirmation, one-/two-file edits, cancellation, malformed responses, stale sources,
resource rejection, original frozen-plan compatibility and unchanged settings.
Evidence: search_confirmation_fix_tests.log, search_confirmation_fix_test_status.json
and search_confirmation_fix_readiness.json under evaluations/runs/. No full-suite
or live-retest claim. Nothing was executed from a model response.

## Fresh review required

Original plan remains unchanged at evaluations/task_manager_search_plan.json.
The command's display code changed after that invocation, so a separately prepared
fresh plan pins its new bytes: evaluations/task_manager_search_fresh_plan.json,
SHA256 `3ca3face62471720ce5051d4d36dd6fcdbb09503458b48bb1780cdd531714e80`.

Task, source snapshot, model, full request template, acceptance, permissions,
six-operation budget, output cap and HTTP180 timeout are unchanged. Only command
display identity and predecessor/failure metadata differ. Fresh-plan tests compare
the task/template directly with the original; generation remains disabled.

A new approval is needed for one CLI invocation and at most one Coder 3B response,
with fresh mandatory 4 GiB RAM/10 GiB commit and model/source/request verification.
No retries, tests, execution, source application or policy changes are included.
Do not silently reuse the expired invocation or bypass an unexpected check.
