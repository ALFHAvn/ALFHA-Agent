# Focused Qwen3 candidate binding — offline validation complete

Implemented under the offline-only approval of `FOCUSED_VALIDATION_REVIEW.md`
at `498758e`. **No candidate, generated test, real container, fresh isolation probe
or live model request ran.** Native execution remains disabled by default.

## Exact identity

New profile: `reviewed-task-manager-focused-pending-v1`, implemented in
`evaluations/task_manager_focused_pending_profile.py`.

| Module | SHA256 |
|---|---|
| main.py | f2478a5f77f6d505c1f2d6e25c298fbdf6d0266a5370b31a69b23402da4e654e |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |

The actual retained main snapshot and storage bytes were hash-checked independently
of the portable test fixture. Candidate text in tests is inert data, never imported
or executed. Missing, changed, extra or unauthorized module names are rejected;
the binding accepts no caller-defined hash overrides. Its source-hash mapping is
read-only. The old hand-authored profile, original worker and project sources are
unchanged; its identity remains
`9d124a9a8899a37147948b5b62050c71a187af7f98b7959b7303f23a853b171f`.

The new profile identity is
`e82456a9b4cef97f454763341dd8a5b6be4ed01396be8ecf700a59ee8ae4e74e`.
It binds the new profile code, reviewed reference implementation, fixed manifest,
worker, audit/transport/verification sources, exact hashes and approved image.
Changes to these dependencies invalidate saved job identities.

## Reuse and default-deny boundary

The binding reuses the reference's strict fixed-case reader and input-only provider,
base-worker hash checks, filesystem audit and transport-evidence verification. Its
materialized worker differs from the reviewed reference worker only in the main
source hash and profile-name literals; each replacement must occur exactly once.
The worker file is never edited or imported on Windows.

Host grading is separately bound so the historical profile need not be changed or
have its globals patched. A deterministic AST comparison verifies the grading
statements match the frozen reference rules. It checks exact identity, output,
return code, storage preservation/update, every call and scratch inventory; it
does not trust candidate success flags. Expected answers stay host-only.

Every prepared job binds source texts/hashes, case, nonce, reconstructed program,
program/profile/worker hashes and immutable image. Missing or inconsistent fields,
unsafe image choices and execution_authorized=true are rejected. `execute(...)`
always returns blocked even when given authorized=True. Job construction and
saved JSON provide no permission to execute.

Docker policy/transport are untouched: network none, non-root UID 65534, read-only
root, dropped capabilities, no-new-privileges/seccomp, no host mounts, one CPU,
256 MiB memory, 16 PIDs, two-second wall limit, 1 MiB tmpfs and 64 KiB transport
output limit. Existing audited scratch/storage and shared CLI-capture limits stay
in place. No general Python subset or arbitrary filesystem operations were enabled.

## Actual tests

**99/99 focused tests passed**, including 14 new binding tests and existing storage,
CLI, pending, execution-policy and Docker-transport unit tests. New cases cover:

- All eight jobs/nine calls using synthetic observations and parsed wrapper text.
- Exact worker deltas, unchanged reference identity and no hidden expected answers.
- Missing/changed sources, traversal/extra scope, incomplete/forged bindings.
- Worker/case/input drift, unknown cases, attempts to enable execution.
- Forged frames, incorrect outputs/state, scratch leaks and per-call checks.
- Missing probes, daemon identity changes, unsafe inspection, timeout and cleanup
  failures, runtime errors, output limits and non-mutating data handling.

An initial test-helper error attempted to construct a synthetic response from an
intentionally malformed job before reaching validation. That log was preserved;
the helper was corrected and the complete focused selection rerun successfully.
No production-profile failure was hidden or converted into passing evidence.
Tests are registered with the existing full regression runner; no full suite or
native integration run was performed in this offline milestone.

Four protected project snapshots and eleven existing worker/policy/fixture files
were verified unchanged. Temporary Git staging was empty. Test and integrity
reports are retained locally as `evaluations/runs/focused_binding_*`.

## Proposed separate execution approval

The frozen offline packet is
`evaluations/runs/focused_pending_execution_review.json`, SHA256
`dc0d251c13d2ea46d01fbb7253a9c46b6fbe2e0306ecab579c18f79b51fd126c`.
It contains **eight Docker jobs with nine fixed direct CLI calls**. This reconciles
the approval's “nine-case” wording with the unchanged manifest; no ninth job or
new expected result was added. Case manifest SHA256 is
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`.

Case IDs: mixed_pending, plain_list, all_completed, empty_storage, absent_storage,
malformed_json, invalid_shape, complete_then_pending (two calls).

Proposed scope, **not authorized by offline approval**: verify fresh resource
readiness and all exact packet/source/image identities; run all eleven mandatory
fresh isolation probes; only then execute these eight jobs through the existing
Docker transport and strict host grader. No retries, extra cases, legacy candidate,
source application or policy expansion. Stop immediately on mandatory readiness,
isolation, runtime-verification or safety failure; preserve evidence and unexecuted
cases. Expire one-time authorization and verify container/staging cleanup afterward.

Image: `python@sha256:2ed6491b93cd49272ee6de2b5a38440c3448360322c089fc23e370722d74179d`.
The packet's policy JSON is review data, not typed runtime verification or a permit;
use the unchanged strict native policy and fresh evidence. Saved verification
reports must not be normalized into a runtime pass.

Mock passing proves the binding/validation behavior tested, **not** candidate
functional correctness or current native isolation. The profile is source-specific,
not a reusable grant for arbitrary Qwen3 code. Passing these fixed cases would not
establish general coding reliability, OS-level CLI packaging or generated-test quality.
