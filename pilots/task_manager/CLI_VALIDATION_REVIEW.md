# Remaining delivery validation: narrow CLI proposal

Preparation only, 2026-10-25. **No policy implementation or execution is authorized
by this document.** Delivered sources and the existing execution profile remain
unchanged. No model request, project tests, candidate code or Docker job ran.

## What has and has not been verified

The exact delivered hand-authored storage implementation passed nine independent
Docker storage jobs previously. Applying that exact source preserved its hash,
permissions and other files. It is not a Qwen3 success.

Current `main.py` already calls complete_task and maps its result to completion
messages and return codes. It has not executed against this implementation. The
drafted test module preserves six baseline methods and adds six completion
methods; static preservation and the twelve-method inventory were rechecked.
It is not delivered and has not executed. Its baseline test_cli_add_and_list
does not test completion. Running that entire suite would additionally exercise
TemporaryDirectory/shutil cleanup and imports beyond the storage-only worker's
fixed operations. Defer that scope instead of weakening the existing audit guard.

## Smallest proposed next scope

Implement a separate **disabled-by-default, exact-source CLI validation profile**
for only these two modules. Reuse Docker transport, ContainerPolicy, mandatory
probes, identity/inspection, bounded output and host-side grading. Do not alter
the current storage-only profile, pure-function policy or filesystem guard.

| Executed source | SHA256 |
| --- | --- |
| storage.py | `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02` |
| main.py | `1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c` |

No arbitrary module names, source hashes, import roots, argv, source paths or
Docker options may be accepted. Fixed case selection determines all inputs.
Load only these exact module bytes inside Docker; keep trusted bootstrap and
stdlib setup separate from candidate code. Use memory module binding for the
fixed storage import rather than a host mount or general project import path.
Do not execute the CLI's module guard or create subprocesses: invoke main(argv)
directly with the fixed --file path under a private container-only scratch root.
This checks CLI logic, not packaging or OS-level CLI launch behavior.

Proposed jobs, each in a disposable container:

| Fixed job | CLI calls | Expected behavior |
| --- | ---: | --- |
| complete_and_list | 2 | Complete b, return 0, print Completed: b; listing shows b complete and Exact unchanged |
| repeated_completion | 3 | Complete b twice, then list; both completion calls return 0 and state remains correct |
| missing_id | 1 | Return 1, print Task not found: missing; existing storage bytes unchanged |
| absent_storage | 1 | Return 1 with same missing message; do not create tasks.json |
| invalid_storage_shape | 1 | Return 2, print Task storage must contain a JSON list; original {} bytes unchanged |

**Five jobs / eight calls**, not twelve unittest methods. Fixtures contain two
tasks with fixed IDs, titles, order and an unknown field. Exact input, stdout,
stderr, return-code and final-storage expectations are in
`evaluations/runs/task_manager_cli_validation_review.json` (SHA256
`c90de41025a9b5d1a69d8943943c8a526ca5a2ecaa185b179d286d7d71263988`).
Full source hashes and the separately excluded test draft identity are recorded.

Host-side grading must independently check captured stdout/stderr, exact integer
return codes, observed file existence/bytes, decoded JSON preservation and scratch
cleanup. Expected answers stay outside candidate control. Reject malformed,
duplicate, extra, missing or mismatched output frames. Do not trust unittest
claims or CLI output as proof of stored state. Distinguish assertion failures,
runtime errors, policy failures and infrastructure/security failures.

Preserve the approved digest-pinned image, non-root/read-only/network-none mode,
no mounts/credentials, capability/seccomp restrictions, CPU/memory/PID limits,
tmpfs/output bounds, timeout and forced cleanup. If exact imports/argparse/audit
behavior cannot fit the unchanged constraints, fail closed and report that blocker;
do not add filesystem access or runtime exceptions to get a pass.

## Approval stages

1. **Requested now: offline implementation and mocked/trusted-fixture tests only**
   for the exact-source CLI profile and its fixed driver/grader. No candidate
   execution, native Docker jobs, model requests or source application. Require
   fail-closed tests for altered source/cases/argv/paths, malformed observations,
   limits, incomplete verification, cleanup and default denial.
2. After that code is tested/reviewed, request separate approval for exactly five
   native Docker jobs, preceded by all eleven fresh mandatory probes and current
   image/runtime verification. Stop on any mandatory failure; no automatic retries.
   Approval of offline implementation must not enable or authorize these jobs.

No source edits, test delivery or commits in the disposable pilot are proposed.
No generic Python execution interface or expanded execution autonomy is needed.
Even successful CLI jobs would not execute the drafted unittest suite or prove
general software-development competence.

## Actual preparation checks

Read-only hashing/AST inspection confirmed all delivered source identities and
unchanged bytes. Static preservation and the twelve-method draft inventory passed.
These are preparation observations, not behavioral test results. No regression
suite repeated for this documentation/data-only review; prior final integration
remains 90/90. The existing profile's recorded main/test hashes bind its package
but do not authorize executing those modules. That distinction is why separate
offline policy approval is required here.

## Offline implementation completed after separate user approval

The approved exact-source profile and fixed container-only driver are implemented;
see `CLI_PROFILE.md`. Full trusted regressions passed **805/805**, including 14 new
CLI-profile tests. No candidate, CLI, project test module, native Docker job or
mandatory probe executed during this offline stage. Old storage-profile/guard/
Docker restrictions are unchanged. Native execute remains blocked by default.
Stdlib/audit/runtime compatibility remains unverified. The exact five-job review
packet is `evaluations/runs/task_manager_cli_profile_execution_review.json`.
Implementation approval does not authorize executing it; that needs a separate
explicit user decision after reviewing the tested implementation and packet.
