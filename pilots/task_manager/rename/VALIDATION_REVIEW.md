# Rename validation: offline exact-candidate binding implemented

## Reviewed candidate and scope
Source storage.py SHA256:
d5494c37c12d85b906b02d178758586097059ae24bf429a0800640d191fbfb5e
Read-only trusted main.py SHA256:
3b5937ef8379083bfc8507f4364345e05c57fe0beb36592cbd25a48f8667b3dd
Provenance and fixed acceptance/dependency hashes: validation_binding_proposal.json.
Exact snapshots/native report remain under evaluations/runs/task_manager_rename_*.
No candidate code has run. Static completeness is not functional correctness.

## Offline implementation requested (NOT yet approved)
Bind ONLY these two exact sources and acceptance.json. Reuse the existing
Task Manager CLI/storage job builders, check_event filesystem audit boundary,
trusted bootstrap/observation patterns, strict native runtime verifier and
host-side expected-value grading. Do not change older profiles/hashes, generic
registry, Python subset, Docker transport/restrictions or filesystem allowlist.
No automatic execution API: builders return data, execute stays blocked/default off.

The reviewed sources need no additional filesystem operations: existing load/save
use tasks.json plus existing allowed same-directory atomic-save temporaries within
one disposable container scratch root. No other host/container paths, credentials,
network, socket, arbitrary filenames, imports or command options are permitted.
Do not alias this candidate under an old profile or replace the old pinned hashes.
An isolated binding may adapt the existing trusted worker text only with exact
base-source hash and replacement-count guards, as prior Task Manager profiles do.
Do not introduce a general executor or arbitrary task/callback mechanism.

Ten fixed CLI cases/eleven calls use the original acceptance records. Independently
check each call's status/stdout/stderr, complete JSON and required exact unchanged
bytes, plus absence of unexpected scratch entries. Read expected outputs on the
host only. The same-title case uses noncanonical initial JSON to reveal unnecessary
rewriting. Repeated rename must retain content and report success on both calls.

Also observe the REQUIRED save-error propagation case in one separate, exact-scope
trusted storage observer: fixed scratch tasks.json and arguments, trusted save_tasks
fault injection raising the fixed OSError, count one attempted save, require that
same failure type/message escapes rename_task and that persisted bytes are unchanged.
Do not monkeypatch the host/candidate source or expand user-controlled callability.
Only a trusted container observer may install this fixed fault for this one case.
No successful return is allowed when saving fails. A CLI-only happy-path pass must
not be called complete verification if this observation is missing/unsupported.

Use mocked good/bad results and text-only worker inspection to test exact hashes,
incomplete/stale bindings, unauthorized files/args, changed expected manifest,
missing persistence/success returns, wrong outputs, altered unrelated tasks/metadata,
same-title rewrites, swallowed save errors, forged/malformed/extra output, partial
results, runtime/timeout/inspection/cleanup mismatches and disabled execution.
Register any new active test module in the existing regression inventory.
No real Docker jobs/probes, candidate imports, candidate calls or live generation
are included in offline implementation approval.

## Later execution proposal (NOT approved or runnable yet)
At most11 Docker jobs/12 calls:10 CLI jobs with11 calls, plus1 fixed API fault case.
Freeze actual worker/job/profile hashes AFTER offline tests, then obtain separate
explicit execution approval. Require existing2GiB/4GiB Docker readiness, pinned image,
all11 fresh mandatory behavioral probes, exact source/request/acceptance identities,
before/after runtime verification, unchanged resource/time/output limits and forced
cleanup. Stop on any mandatory verification or unexplained runtime/protocol failure;
no retries. Preserve raw evidence BEFORE checking success, expire one-use authority,
and definitively confirm final inventory/staging/source state without interpreting
unknown as clean. No source application or tests on Windows.

This review changes no runtime code/policy. It makes the smallest next restricted
scope concrete: offline exact binding and mocked verification only. Actual source
application remains a separate later review. Attribution remains model-owned matched
record logic in trusted CLI/validation scaffolding, not independently built CLI.


## Offline implementation completed (execution NOT authorized)

Added evaluations/task_manager_rename_profile.py and the small trusted
 task_manager_rename_fault_worker.py observer. Existing CLI worker text is adapted
only after exact base/dependency hashes and replacement-count guards pass; old
files/profiles, filesystem check_event, task registry and Docker restrictions are
unchanged. The API observer imports no candidate module on the host. It installs
the fixed save_tasks fault only in the container-side reviewed storage namespace,
records path/payload/attempt count and exception identity/type/message, restores
the original namespace binding in finally, and observes actual persisted bytes.
No arbitrary callback or caller-selected API is accepted.

Both job modes accept exactly the reviewed two source hashes, fixed arguments and
fixtures; job validation binds current profile/worker/case/program hashes and image.
Extra fields, files, renamed functions, changed fixtures or trusted-status claims
fail closed. Builders return text/data only. execute ALWAYS returns blocked,
EXECUTION_ENABLED=False, even if a caller passes authorized=True. No live CLI or
generic task-registry entry was added. Expected outcomes remain host-side; only
fixtures/argv and fixed fault stimulus enter worker programs. The expected OSError
is graded as an intended observation, while unexpected type/message is a runtime
failure and must stop a later execution batch.

The host reuses unchanged strict native before/after verification and cleanup
checks. Exact JSON values/bytes, status/output, unrelated/nested fields, ID/order,
no-op byte preservation and repeated-call outcomes are independently checked.
Fault grading requires one attempt with complete correctly updated payload and
fixed target, the propagated original failure, no successful return, exact unchanged
persisted bytes and no unexpected scratch entries. Missing data never earns a pass.

Validation: **113/113 focused checks passed**, including12 new test methods plus
existing CLI/pending/search/storage/backend/transport/inventory tests. Negative
subcases cover no persistence, wrong/boolean return codes, field/order changes,
rewritten no-op data, missing/repeated saves, swallowed/wrapped/wrong failures,
modified disk, malformed/forged frames, stale hashes/scope, timeout/output/inspection/
cleanup errors, and default denial. Worker/program syntax is inspected as text;
two observer modes have stable program hashes across fresh process hash seeds.
No candidate/worker function executed. Full suite NOT rerun;1101/1101 remains the
previous allocator-stage result. Regression inventory includes the new active
 test_task_manager_rename_profile module and still excludes the historical copy.

Full focused log: evaluations/runs/task_manager_rename_binding_regressions.log.
Offline result: task_manager_rename_binding_validation_result.json. All reviewed
old dependency hashes and original/protected snapshots matched; staging empty.
No live generation, Docker jobs/probes, source application, system/default-model
change or expanded filesystem/Python policy occurred in this milestone.

## Frozen proposed execution packet (separate approval required)
File: evaluations/runs/task_manager_rename_execution_review.json
SHA256:68c84fae890516f22bb8d8d6582543f4dc8e62f60a44a2c70d83e8cfc59c9ad7
Profile SHA256:ef9fc7fbf9d6c5167fef27f052fdca43bc56ce587b501ae0b1c7307023eb7c6a

The packet contains11 exact job programs/requests:10 CLI jobs/11calls and one
controlled API fault job/one call. Candidate/manifest identity and all acceptance
requirements above remain unchanged. It is data, not execution authority. Before
any separately approved candidate call, run all11 fresh mandatory probes and verify
Docker-host2GiB/4GiB readiness, current pinned image/policy, exact packet/source/
program/profile hashes and source snapshots. Stop on mandatory or unexpected runtime/
protocol failure, no retries. Preserve raw evidence BEFORE evaluating it. Native
transport alone owns the workload lock; do not nest acquisition. Expire authority
on completion/abort and record definitive inventory/cleanup and source integrity.

No real observer integration, persistence, CLI or save-failure behavior is yet
verified for these candidate hashes. Synthetic successful grades demonstrate only
grading logic. Request separate approval for at most11 Docker-only jobs/12 calls;
no model generation, candidate code on Windows or source delivery is included.


## Actual separately approved Docker execution from e36b8b6

All11 fresh mandatory behavioral probes passed before any candidate call. Exactly
11 frozen jobs/12 calls completed with independent host grades passed, no retries.
Every job had verified before/after native runtime identities/inspection, exit0,
no timeout/truncation/incomplete I/O or unexpected stderr, and verified container
removal/absence. Final definitive inventory was saved BEFORE checking it and was
verified EMPTY; authorization expired, cached probe authority cleared, default
profile/backend execution blocked. Source snapshots unchanged, Git staging empty.

| Fixed job | Calls meeting expected outcome | Observed outcome |
| --- | --- | --- |
| rename_first | 1/1 | CLI output/status and persisted state matched |
| rename_completed | 1/1 | CLI output/status and persisted state matched |
| unicode | 1/1 | CLI output/status and persisted state matched |
| inner_whitespace | 1/1 | CLI output/status and persisted state matched |
| same_title | 1/1 | CLI output/status and persisted state matched |
| missing_id | 1/1 | CLI output/status and persisted state matched |
| missing_file | 1/1 | CLI output/status and persisted state matched |
| empty_title | 1/1 | CLI output/status and persisted state matched |
| blank_title | 1/1 | CLI output/status and persisted state matched |
| repeat | 2/2 | CLI output/status and persisted state matched |
| save_error_propagates | 1/1 | one save attempted; original OSError propagated; disk unchanged |

The controlled OSError is the intended test stimulus, NOT an unexpected runtime
failure. Both repeated calls passed; same-title/no-op cases retained their exact
noncanonical JSON bytes, and missing/invalid cases left storage unchanged/absent.
Save-failure observation verified one attempt to the scoped target with the complete
correctly updated payload, the original failure identity/type/message escaping,
no successful return and persisted bytes unchanged. No new model request, source
application, candidate modification, expected-result edit or policy change occurred.

Full per-call observations, source/program bindings, raw stdout/exit/inspection,
probe evidence and cleanup commands are retained in
 evaluations/runs/task_manager_rename_functional_result.json.
Result SHA256:87304c04ce46d86d7dac4029d8ee3e21ac77073ba20564a4476fd2f67404416f
Exclusive one-use marker: task_manager_rename_functional_consumed.json.
Final closure: task_manager_rename_functional_closure.json. No extra Docker
confirmation was run after the successful recorded final inventory; subsequent
regressions/inspection were offline only, not candidate/container operations.

Post-run resource readiness passed and113/113 focused offline compatibility tests
passed, log task_manager_rename_functional_post_regressions.log. Full suite was not
rerun; the previous1101/1101 result remains historical. No security/runtime anomalies
were recorded. Historical unrelated runtime/inventory failures are not explained
by this pass. Results support only these fixed cases and model-owned matching-case
logic in trusted CLI/validation/search scaffolding, not general coding reliability.

Exact reversible storage.py-only delivery is prepared in APPLICATION_REVIEW.md;
no source was changed and separate application approval is still required.
