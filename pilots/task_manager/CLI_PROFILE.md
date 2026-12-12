# Exact-source CLI profile — offline implementation

Implemented under the user's offline-only approval of the review at `9f055e4`.
**No candidate code, project tests, CLI calls, native Docker jobs or isolation
probes have run during this implementation. Native execution remains disabled.**

## Scope and reuse

`evaluations/task_manager_cli_profile.py` builds job data and independently grades
observations for only five fixed CLI cases. `execute(...)` always returns blocked;
there is no native CLI, approval flag, environment override or saved permit.
An approved future one-use operator must use the existing verified Docker backend.
Do not hold an outer workload lock around that transport's own exclusion guard.

Only these two exact UTF-8 module sources are accepted:

| Module | SHA256 |
| --- | --- |
| storage.py | `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02` |
| main.py | `1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c` |

This is the delivered hand-authored implementation plus the unchanged CLI,
not any failed model candidate. test_storage.py and README.md are not executable
inputs. The current storage-only profile, pure-function policy, audit guard,
Docker transport and isolation limits are unchanged. The new profile reuses the
existing strict isolation-identity validator and container inspection validator.
It adds its own strict CLI observation protocol rather than inventing passing
storage observations to reuse a different grader.

The fixed case manifest is `cli_cases.json`, copied as data from the approved
review and byte-pinned to
`ca138c60e43d65254d27f5afad7aef7eae4f080936658acf52c3cf243445d5d9`.
It contains host-only expected outputs/return codes/states. Its input portions
must match a fixed input-only definition shared with the worker. Formatting or
line-ending changes also fail the pin; no automatic normalization occurs.

## Container-only worker boundary

`evaluations/task_manager_cli_worker.py` is read as text, never imported or called
on the host. It refuses non-Linux, any UID other than 65534 or a missing container-marker
environments, rechecks source hashes and exact request schema, and validates case
inputs against its fixed input definition. Trusted stdlib bootstrap precedes the
unchanged supplemental filesystem audit hook. No candidate module executes before
that hook. The source storage module is bound in memory under its fixed name,
then only the fixed main module is loaded. No general project import roots or
caller-chosen module names exist; neither module guard runs.

Each case creates one private container-local directory with only tasks.json.
main(argv) receives a fixed --file path there plus a fixed reviewed command list.
No arbitrary argv, paths, source hashes, Docker options, host mounts, credentials,
socket, subprocess or unittest cleanup capability is exposed. The original audit
guard still denies out-of-root data operations, links, process/network operations
and unsupported audited filesystem operations. It is defense in depth for exact
reviewed code, not proof that all arbitrary Python metadata access is intercepted.

Storage bytes per observation are capped at 16 KiB. Shared captured CLI stdout/
stderr budget is 8 KiB per job; complete frame and transport output remain bounded
by the existing 64 KiB limit. Container memory/CPU/PID/tmpfs/wall timeout and forced
cleanup remain unchanged. A separate disposable container is required for each
job. Container destruction owns scratch cleanup; no host recursive cleanup occurs.

## Five jobs / eight direct CLI calls

The jobs exactly match `CLI_VALIDATION_REVIEW.md`: complete then list, complete
twice then list, missing ID, absent storage, invalid storage shape. Worker requests
contain only exact sources, identities, fixed initial bytes and fixed arguments;
expected answers are not sent. The host checks exact stdout/stderr, integer CLI
return codes, file existence, persisted JSON and preservation of unrelated fields/
order, unchanged bytes where required, and an exact final scratch inventory.
Every call's observed state is graded, not only the final message.

The worker's process exit status and each CLI function's return code are distinct:
invalid storage is a passing fixed case when main returns 2 with the expected
message and unchanged bytes, while the trusted observation driver exits normally.
Unknown runtime exceptions remain runtime errors. Strict frame schemas reject
duplicate/nonfinite JSON, extra frames/fields, mismatched identities, missing calls,
invalid types/base64, oversized observations and output. CLI claims of completion
cannot substitute for persisted-state observations.

Failure categories are explicit: `job_policy`, `runtime_verification`,
`result_protocol`, `runtime`, `functional_assertion`, or null for passed grading.
`policy_decision` records accepted exact-source/fixed-input validation separately
from behavioral results. PermissionError is recorded as a runtime symptom; it does
not by itself prove which permission/audit check caused it. Missing evidence never
becomes a pass. No failed inspection is automatically retried.

## Integrity and authorization

Job validation reconstructs the exact program and checks source/input pins,
request IDs, image, program hash and profile hash. Recomputing a modified program
hash does not authorize it. Profile identity binds this module, worker, case
manifest, reused storage validator/audit guard, backend/transport/probes and image
manifest. Every job remains execution_authorized=false. Reading a report, building
or grading a job cannot grant native execution. Caller-supplied reports are
consistency evidence, not cryptographic proof of a real container run.

Before any separately approved execution, the trusted operator must verify fresh
Docker readiness, approved image, all eleven real mandatory probes, exact current
profile/source/case hashes and pre/post runtime identity. Stop immediately on any
mandatory failure. No arbitrary path permission or stronger container capability
may be added to make a failing CLI invocation work.

## Remaining limitations

All implementation validation is offline/mocked. Source/AST inspection and passing
mock grades establish no actual CLI outcome or new runtime-isolation guarantee.
Stdlib imports, argparse localization and audit compatibility inside the pinned
container remain unverified. If they fail under the unchanged restrictions, stop
and report the blocker rather than silently permitting more access.

Direct main(argv) tests CLI logic, not an OS subprocess invocation, installation
or packaging. Only the fixed valid argv sequences are supported; argparse syntax
errors/help and arbitrary file arguments are not included. The drafted twelve
unittest methods remain undelivered and unexecuted. The original pilot retains
only the approved storage.py modification. No model performance improvement is
claimed. Execution still needs separate approval after this implementation review.

## Actual offline verification

The full trusted regression suite passed **805/805** in 1,257.056 seconds under
resource readiness and serialized workload checks, including **14 new CLI-profile
tests**. An earlier focused run passed 64/64 before the final failure-domain test
was added; the final full run covers that addition. Counts overlap, not cumulative.

Mock tests cover five synthetic case grades/eight call observations, exact source
and case pins, forbidden files/paths/argv, program/image/profile tampering, default
denial, malformed/duplicate/extra output, wrong return/state/bytes, captured runtime
errors, timeout/output/cleanup failures and incomplete/unsafe isolation evidence.
The candidate and worker are never imported/executed by these tests. Trusted
wrapper programs are AST-parsed only. Fixed cases match the approved review data.
This verifies fail-closed host behavior, not native CLI compatibility or security
probe outcomes. Logs: `evaluations/runs/cli_profile_full_regressions.log`,
`cli_profile_full_regression_status.json`, `cli_profile_regressions.log` and
`cli_profile_readiness.json`.

The review packet `evaluations/runs/task_manager_cli_profile_execution_review.json`
binds tested source/profile/case/image identities and the five fixed job programs.
It is data only, not an execution grant. Request separate explicit approval for
one invocation of those five jobs, preceded by eleven fresh mandatory probes.
Unexpected runtime/policy compatibility failures must stop the invocation; do
not change restrictions or retry. The existing default-deny entrypoint stays off.

## Separately approved native verification completed

On 2026-10-26 (Asia/Saigon), **11/11 fresh probes and 5/5 jobs (8 CLI calls) passed**
under separate user approval, with successful pre/post verification and cleanup.
The reviewed imports/argparse/audit paths are now tested for these fixed inputs;
broader compatibility remains unverified. See `CLI_RESULTS.md` for exact evidence
and limits. Authorization expired, default execute remains blocked, sources were
unchanged, inventory/staging were empty, and post-run regressions passed 65/65.
The drafted unittest suite was not executed.
