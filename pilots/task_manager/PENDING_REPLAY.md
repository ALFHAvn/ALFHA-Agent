# Explicit historical JSON replay

2026-10-26. The saved pending-list run can now be regraded offline through
`evaluations.pending_report_replay`. No candidate/probe/model execution or source
application is performed. Runtime validators, profiles, worker, audit guard and
Docker transport remain byte-identical. Native profile digest remains
`9d124a9a8899a37147948b5b62050c71a187af7f98b7959b7303f23a853b171f`.

## Representation fix, separate from runtime policy

The original failure remains reproducible: the strict native validator rejects
JSON-loaded policy.host_mounts=[] where its in-memory contract requires (). The
native validator and its negative regression are unchanged.

The new reader explicitly selects schema `pending-cli-historical-json-v1` for
complete eight-job pending-profile reports. It compares **the complete JSON policy**
against the fixed policy's wire schema using type-sensitive equality. Only an
explicit empty host_mounts array is valid there. Missing/null/nonempty mounts,
extra/missing policy fields, bool/int/float substitutions, changed network or
resource settings are rejected. This is not a recursive list-to-tuple converter,
a guess about missing evidence, or acceptance of expanded permissions.

Only after that comparison, a private copy decodes that known field into its
in-memory tuple representation. Every required identity copy is checked: before/
after identities, identity_after, current observed identities, and raw execution
identity. The unchanged native host grader then validates the jobs, probe/identity
evidence, actual inspections, cleanup, frame and per-call observations. Expected
answers remain the original fixed host manifest. No original object/file is edited.

The public output contains historical grades only, never decoded verification
objects or permits. `fresh_runtime_verification=false`, `evidence_authenticated=false`,
`execution_authorized=false` and `source_application_authorized=false` are explicit.
Embedded pass flags, approvals and source/report paths are not authority or file
access instructions. Missing complete-report schema has no successful overall score.

## Use

```powershell
.venv\Scripts\python.exe -B -m evaluations.pending_report_replay evaluations/runs/pending_profile_native_result.json --expected-sha256 0f99df84bfdc6e0e125b33c2aa42e243f694966b93b434cef7272103d9b7d44b
```

The CLI uses existing regression resource/workload checks, requires an explicitly
selected path and SHA-256, bounds reads to 32 MiB and rejects duplicate JSON keys,
non-finite values or byte/hash mismatch. It does not follow embedded paths. A hash
identifies selected bytes; it is not independent authentication. Exit 0 means all
fixed historical grades passed, not runtime freshness or application approval.
Unknown/partial reports and a changed native profile are rejected rather than
silently migrated. Other profiles/formats require separate explicit schema review.

## Actual results

- **63/63 focused trusted regressions passed**, including thirteen new codec tests.
  Negative cases cover every identity copy, malformed/missing policy/probes,
  unsafe inspection, timeout/cleanup, job tampering, output forgery, changed
  arguments, partial reports, file bounds/hash checks and busy resource gates.
- The preserved 31,187,608-byte native report regraded **8/8 historical jobs** under
  the explicit schema. No candidate job was rerun. The actual CLI was also exercised
  against the hash-bound report; later provenance/busy-gate changes are covered by
  the release tests. Source-report SHA-256 stayed
  `0f99df84bfdc6e0e125b33c2aa42e243f694966b93b434cef7272103d9b7d44b`.
- Protected runtime code hashes stayed unchanged; the native execute entrypoint
  remains blocked. No new Docker readiness checks or native probes were performed.
  The earlier 838/838 full-suite result is historical; no new full run is claimed
  for this isolated offline reader.

Evidence under `evaluations/runs/`: `pending_replay_release_regressions.log`,
`pending_replay_release_readiness.json`, `pending_replay_release_status.json` and
`pending_profile_historical_release_regrade.json`. Earlier replay failure and raw
native report are preserved unchanged. No generic runtime or execution pipeline
now loads saved reports as permits.

Remaining limits: this verifies consistency of historical data, not its independent
authenticity, current Docker state, current source state or general correctness.
It does not explain the older runtime-verification anomaly. Native code still
requires fresh checks and separate approval. Next prepare a minimal reversible
main.py delivery review for the functionally tested hand-authored feature; do not
apply source changes or credit it to Qwen3 without the appropriate evidence.
