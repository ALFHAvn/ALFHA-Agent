# Guarded offline selected-region review

`region_review.py` is a reusable **offline-only** adapter around the pure resolver.
It accepts a supplied fixture proposal, not a callable model client. Its CLI is
offline only: no generation, source application, execution or report-resume route.
Existing interactive v2 behavior and model defaults are unchanged.

## Offline selection and confirmation

```powershell
.venv\Scripts\python.exe -B -m region_review
```

Enter the absolute source root, task, exact read/modify filenames and inclusive
start/end line numbers, then optional read-only context files. The command uses
the existing guarded inspection and resource gates. It displays source identity,
file scope/hashes, exact selected lines (including blanks), current region IDs,
the manifest digest and retained report path, with terminal controls escaped.

Type `stage-offline MANIFEST_DIGEST` using that exact displayed digest, or `cancel`.
After confirmation select the exact path to a supplied UTF-8 v3 proposal JSON file.
Only a bounded regular file without linked ancestors is read (65,536-byte maximum).
Prepare the fixture outside the source repository: creating it inside the source
after selection changes the snapshot and will cause stale-source rejection.
Use only the displayed current IDs; historical preview IDs cannot be replayed.
No file content is treated as a Python/shell command or a model request.

`handle.preview()` and `handle.prompt(input_fn=..., emit=...)` expose the same
flow for trusted callers. Confirmation records scope and digest but does not
authenticate a human or approve candidate correctness. The underlying data-only
API remains available to trusted offline test callers; this prompt is not an
execution/source-application authorization mechanism.

Cancel/EOF/interruption before staging consumes the handle and retains the report.
A wrong digest, invalid file or malformed proposal stages nothing; no automatic
repair or retry occurs. After staging, the CLI displays the diff and report path.
Exit 0 means cancellation or structural review readiness, never functional success.
Other failures return 2. `--help` does not inspect source; unsupported flags,
including --generate, --execute and --apply, are rejected before prompting.

## Trusted caller interface

`open_region_review(request, selections)` validates the original task/file scope,
uses existing resource/workload gates and guarded Git inspection, and binds exact
source ranges through `selected_regions.prepare_regions`. It returns a one-use
`OfflineRegionReview` handle and retains an initial report at `handle.report_path`.
The context is bounded to 65,536 serialized bytes; no silent truncation occurs.

Selections must have exactly filename/start_line/end_line. Only authorized
read/modify files can be selected. One unique nonempty region per file, at most
six, must cover all required change files. Read-only files remain context only.
See [region protocol design](SELECTED_REGIONS_DESIGN.md) for strict v3 response
shape and exact newline/target rules. The copied manifest is inspectable through
`handle.report()`; copying or loading it cannot create another handle.

`handle.stage(response_text)` consumes one supplied offline document. The adapter
rechecks readiness, inspects a fresh owned Git workspace and passes its observed
contents/snapshot to the pure resolver. Known IDs resolve to exact targets using
existing batch validation. Invalid batches produce no temporary writes. Accepted
results are written only through existing authorized temporary-workspace methods.

After each successful write, the adapter captures diff, file statuses and snapshot
hashes. Static validation runs without compilation or execution. A source change
stops further writes; interruption or write/checkpoint failure stops the task.
Owned staging is discarded, then another guarded observation verifies source
state. Unknown cleanup/source evidence cannot yield a ready result. Cross-file
temporary writes are not an OS transaction; partial temporary changes may exist
before cleanup and are retained in the last available checkpoint or in-memory
report. The primary repository is never written or rolled back.

The session is consumed before staging/readiness checks, including failures.
`cancel()` also consumes it and records no current-source guarantee. There is no
automatic retry, correction, version fallback or persistent authority. A failed
checkpoint may leave only the previous checkpoint; save errors propagate instead
of claiming evidence persistence. Use the retained path and original failure when
diagnosing an interrupted operation, never reload it as authorization.

## Evidence and result interpretation

Reports retain explicit request/scope, starting snapshot/commit, selected regions,
initial contents, bounded supplied proposal, resolver charges/errors, temporary
paths written, combined diff, final snapshots/hashes when captured, validation,
advisory Python notes and cleanup status. Oversized or non-string input is rejected
before raw retention. Parsing, integrity or persistence errors are not repaired.

`ready_for_human_review` requires static checks, all required file changes, verified
source preservation and confirmed staging discard. This is structural readiness,
not functional correctness or human acceptance. Reports always record zero model
requests, source_application=false and candidate_execution=disabled. `source_unchanged`
is null when fresh evidence is unavailable, never an assumed clean state.

Evidence lives in a fresh owned `alfha-region-review-*` temporary directory outside
the source. Writes are atomic checkpoints with ownership, identity, link and
previous-digest checks; tampered evidence is not overwritten. Evidence directories
are retained, not automatically purged. External temporary cleanup can remove them.
Local same-user code can tamper with process memory; these checks do not provide
human authentication or protection against an arbitrary malicious local process.
Source observations are not exclusive locks or sustained stability guarantees.

The adapter reuses `review_audit._observe` for guarded inspection/discard rather
than introducing a second filesystem/Git inspection policy. Any future refactor
of that helper must preserve both consumers' safety tests.

## Live integration remains unavailable

A future live adapter still needs an owner-visible region confirmation, strict
current-session JSON schema, separate one-request approval, completion/transport
gates and complete interruption diagnostics. Review that design before adding
model calls. A saved offline fixture/report is never a live plan or permit.
The current adapter does not authorize new Task Manager generation or execution.
The [live-boundary review](REGION_LIVE_BOUNDARY.md) specifies the separately gated
generation lifecycle. Its `region_request.py` helper builds schema/payload data
only; it cannot send requests or grant authorization.
[REGION_GENERATION.md](REGION_GENERATION.md) now documents the distinct confirmed live API. This offline
adapter/CLI still performs no model requests; no saved report can authorize one.

## Actual validation

Final focused run: 52/52 passed in 77.214 seconds (14 guarded adapter tests,
20 resolver tests and 18 saved-report/acceptance tests). Initial 32/32 overlaps
this final run and is not additional unique coverage. Real disposable Git tests
cover partial temporary writes, external changes during staging, unavailable final
source evidence, simulated unconfirmed cleanup, checkpoint failures and tampered
reports. Existing parser compatibility remains covered by the prior resolver
milestone. No new full-suite or model-performance result is claimed.

Local evidence: `evaluations/runs/region_review_final_readiness.json` and
`region_review_final_tests.log`. Test-owned staging and report folders are cleaned
by the fixture teardown; retained historical demo/evaluation evidence is untouched.

Owner-preview follow-up: 43/43 focused tests passed in 101.593 seconds: nine new
prompt/CLI tests, 14 guarded-adapter tests and 20 resolver tests. Coverage includes
digest confirmation, source changes after preview, cancellation/EOF/interruption,
bounded/invalid UTF-8 input, explicit permissions, escaped controls and no-work help
or unsupported flags. Evidence: `evaluations/runs/region_prompt_readiness.json`
and `region_prompt_tests.log`. This overlaps previous results; no full suite,
live model improvement, generated-test execution or new source permission is claimed.
