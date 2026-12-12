# Failed-context correction: stopped before generation

Current status: a subsequent fresh approval also stopped before the CLI because
the external verifier was invoked without project-root imports. Both invocations
sent zero model requests. Neither authorization remains active. See the separate
second-abort record at the end; the first failure evidence below is unchanged.

One approved invocation at b9aab49 was cancelled before confirmation. **Zero model
requests, zero responses, zero edits, 0/6 operations.** No candidate code/tests ran,
no source changes were applied and no retry occurred. This is an external verifier
execution-context error, not a model result or an ALFHA task-completion failure.

## Confirmed sequence

The frozen plan, exact failed-context source, original source states, acceptance
manifest and installed Coder 3B digest passed read-only checks. Generation resource
readiness passed (roughly 4.9 GiB RAM and 18.5 GiB commit headroom). The native
coding_review command displayed its request and waited for current confirmation.

Codex ran the external read-only preview verifier in the default sandbox, while
preflight and the waiting CLI ran outside that sandbox. These processes resolved
different temporary roots:

- Preflight/CLI: [local path redacted]
- Verifier: a sandbox package's AC\Temp under the user's AppData\Local\Packages.

The preflight inventory listed 50 existing user-temp review directories. The
verifier saw zero in its own root, hence zero new directories. Its generic
`Ambiguous new review identity` assertion means expected-one was not satisfied;
there was no evidence of multiple competing new user-temp reviews.

Codex did not send a digest after that failure. It sent cancel to the same waiting
CLI, whose saved result records cancellation, authorization expiration, zero model
requests and discarded staging. No retry or alternate confirmation was attempted.
This was an avoidable operator execution-context mistake; the missing-evidence
check correctly failed closed.

## Evidence and final integrity

Preserved local evidence in evaluations/runs/:

- search_failed_context_consumed.json: immutable initial one-use claim; it cannot
  renew an approval. Final expiration is recorded in the cancelled report/summary.
- search_failed_context_preflight.json: successful initial identity/resource checks.
- search_failed_context_verifier_environment.json: wrong-root observation, zero new.
- search_failed_context_live_result.json: exact cancelled CLI report, SHA256
  e6f4700fd2507f1b01575b359137b5ba7faae5baf2d849953cf9dee7205d5313.
- search_failed_context_abort.json: failure classification/object and source checks.
- search_failed_context_abort_binding_check.json: post-abort read-only identity check.

There was exactly one new user-temp review. After cancellation, a read-only check
in that context verified that its source snapshot, file hashes, region ranges,
normalized frozen template and reconstructed payload hash all match the approved
plan. This diagnosis creates no confirmation/grant and cannot resume the cancelled
request. The original failing helper remains preserved unchanged.

All six protected original repositories and the disposable failed-context repository
remain unchanged. Temporary Git staging is empty. Default live generation is still
disabled, and the one-use authorization expired. Docker was not invoked; no fresh
Docker inventory or isolation result is claimed. No production/test code changed,
so regressions were not rerun for this documentation-only outcome. The preparation's
55-test result remains historical, not a new run.

## Required procedure before any fresh attempt

Do not change the controller, frozen request, timeout, resource thresholds or source
permissions to work around this error. Do not restart the consumed invocation.

A separately approved fresh invocation must use a new one-use claim and record the
resolved review temporary root explicitly during preflight. Run the preflight,
CLI and verifier in the same execution context. Compare the verifier's resolved
temporary root to that recorded root **before launching the CLI**; reject missing
or different roots rather than searching alternative roots as a fallback. Then
retain the exact-one review, full source/region/template/payload checks and
failure-dependent confirmation. Never transcribe a wrapped digest manually.

The post-abort same-context binding check confirms the intended comparison works
for this saved report. It does not authorize generation or prove future readiness.
Any future live correction still needs fresh explicit user approval. No model
correction capability was measured by this aborted invocation.

## Subsequent fresh approval: helper import failure

At 7f66b55, the new one-use preflight recorded review_temp_root and passed frozen
plan, source, resource and exact model checks. Before starting the CLI, Codex
invoked the verifier directly as a script under evaluations/runs. That invocation
could not import the root git_checkpoints module and failed at import, before
its context check. This is another avoidable operator command error, not a model
failure or an isolation-policy mismatch. No CLI was started and no confirmation
was issued. The new invocation stopped without retry; its authorization expired.

Preserved evidence:

- evaluations/runs/search_failed_context_fresh_consumed.json: separate claim.
- search_failed_context_fresh_preflight.json: passed initial checks.
- search_failed_context_fresh_abort.json: ModuleNotFoundError and final integrity.
- search_failed_context_helper_tests.log/.json and helper_readiness.json (all
  filenames in this last group have the search_failed_context_ prefix).

All six original sources and the failed-context repository remain unchanged; no
new review directory or temporary Git staging was created. Zero model requests,
responses, edits and candidate executions. Default live execution remains disabled.
The frozen task, expected outputs, permissions and controller were not changed.

The corrected helper invocation runs from the project root using Python's -c and
runpy.run_path, with sys.argv explicitly containing --context-only. It does not
invoke the nested script as the interpreter's entry file. Post-abort offline tests
verified that project-root imports and same-root checking work, while a wrong or
missing recorded root fails closed: 3/3 passed behind the unchanged regression
resource gate. They emitted no confirmation digest and did not start the CLI or
resume the task. The full live sequence remains untested after these operator fixes.

Any future separately approved attempt needs a new claim, matching execution
contexts, the tested project-root helper invocation and unchanged mandatory checks.
Do not reuse either consumed claim or silently turn this diagnostic into a retry.
