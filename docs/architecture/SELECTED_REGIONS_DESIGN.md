# Content-bound selected edit regions — offline design

Status: design plus an offline-only data resolver prototype. No interactive option,
live request, execution or source-application path is enabled. Existing interactive
protocols/defaults remain unchanged.

## Problem and intended scope

Two Task Manager responses copied an extra blank line into the same old_lines
target. Strict atomic rejection correctly prevented any staged edit. More prompt
advice did not fix completion in the single follow-up. Separate proposal defects
(nested function, no persistence, broken tests) also remained.

Remove old-source reproduction from the model's job, without normalizing source
or accepting a fuzzy match. A trusted owner/controller selects an exact contiguous
region from an already authorized file. The controller retains its bytes and
identity; the model returns replacement lines referencing an opaque region ID.
This only addresses target selection. It does not establish coding correctness.

## Preparation and binding

1. Validate the ordinary request and explicit read/modify file allowlist using the
   existing source-root, Git, text, size and link guards. Read-only context remains
   read-only. No automatic additions to the request are permitted.
2. Require explicit owner/controller ranges: exact POSIX filename and 1-based
   inclusive start/end line numbers. Integers must exclude booleans; endpoints must
   be in bounds. One nonempty contiguous region per mutable file, at most six in
   the session. No overlapping regions or multiple regions per file.
3. Split exact decoded UTF-8 source on LF without newline conversion. Keep empty
   elements and any CR characters. Select the specified elements and join with LF.
   Retain the precise selected substring and offsets. Require a nonempty target
   that occurs exactly once, preserving current ambiguous-match rejection.
4. Retain a private session manifest: random session nonce, request digest, full
   guarded source snapshot/starting commit, per-file full byte hashes, region
   offsets/ranges/bytes/hashes, exact file scope and policy version. Generate an
   opaque ID for each region bound to that session and manifest. IDs are labels,
   not authority, authentication or secrets.
5. The owner sees the complete source ranges, context, file permissions and hashes
   before generation approval. Region selection never grants generation approval.
   If imports and new tests require changes far apart, select a larger contiguous
   region explicitly, possibly the whole file. Do not expand it after a response.

For Task Manager, a possible owner-selected range is storage.py line 61 only,
the unfinished raise statement. A test-file region may need the entire file to
cover imports and appended tests. These are design examples, not an activated
selection or an authorized new benchmark. Do not infer regions from failed text.

## Proposed opt-in response schema

Illustrative document (the ID is a placeholder, not a usable handle):

```json
{
  "version": 3,
  "changes": [
    {
      "operation": "replace_region",
      "region_id": "owner-selected-session-region-id",
      "new_lines": ["    return False"]
    }
  ]
}
```

The example demonstrates shape only; returning False is not a Task Manager solution.
Require exactly the displayed keys, integer version 3, a nonempty changes array
and distinct known IDs. No filenames, paths, old text, hashes, offsets, extra
fields or mixed legacy operations may be supplied by the model. Unknown, stale or
cross-session IDs fail closed. No JSON embedded in prose or native tool recovery.

Use existing strict JSON parsing (including duplicate-key rejection), 65,536-byte
response bound and v2 line-array rules. new_lines must be a string array with no
CR/LF characters inside elements. Join with one LF; no implicit trailing newline.
An empty final element explicitly appends LF to replacement text, not to the file
as a whole. Existing surrounding file bytes remain untouched, so callers must
consider the newline outside the region too. Empty new_lines means empty text,
not file deletion. Do not silently repair malformed escaping or whitespace.

## Validation and isolated staging

- Accept one response for the explicitly enabled session. Count each proposed
  change, including rejected ones, against the existing six-operation budget.
  Malformed envelopes consume one; oversize batches consume the remaining slots
  and stage nothing. No corrective requests or automatic retries.
- Recheck the complete source snapshot and exact file hashes, existing link/path
  guards, the manifest identity and the expected temporary workspace state.
  Missing evidence is failure. Never search new source for a similar target.
- Resolve IDs only through the trusted live manifest. Reverify every target's
  bytes, offsets, hash and unique exact occurrence. Verify resolved filenames are
  still explicitly read/modify authorized. A model cannot choose another file.
- Convert resolved targets internally into existing exact replacement inputs and
  reuse pure batch validation. Preserve one replacement per file, result-size
  and UTF-8 limits, no-op rejection and atomic prevalidation. Do not send the
  internally derived target back through a model or reinterpret it as a command.
- Simulate every replacement before writing. Stage only in the existing owned
  disposable Git workspace. Runtime writes are not an OS transaction: a failure
  may leave partial temporary edits; report them and discard only owned staging.
  The real source is never written or rolled back.
- Record protocol version, session/manifest digest, selected ranges and hashes,
  proposed IDs, resolutions, rejected operations, budget, exact diff/candidates,
  static validation, independent review notes and cleanup. Region resolutions are
  neither native tool calls nor recovered proposals; report them separately.

## Session and security boundaries

A live handle is one-use and process-local. Validation attempts consume it even
when rejected. Cancellation, source change, interruption, completion or failure
ends it. A failed/unverified cleanup never permits another attempt automatically.
Saved JSON, copied reports, manifests and IDs cannot construct or resume authority.
Fresh review needs fresh explicit scope, region selection, IDs and approval.

Hashes detect changes against trusted live state; they do not authenticate a
human or protect against arbitrary malicious code running as the same user.
Source snapshot checks remain observations, not exclusive locks against editors.
No source-application, concurrency or functional-safety guarantee is added.

Keep v1/v2 and historical payloads unchanged. Implement any future prototype as
offline-only and opt-in; reject v3 in existing interactive mode until separately
reviewed. Do not infer authorization from an operation name or version number.
Docker policy, default Qwen3 settings, six-operation limit and execution gates
remain unchanged. No generated Python runs during preparation or inspection.

## Evidence and tradeoffs

Read-only measurements verified all four source/fixture hashes unchanged. The
unique storage stub target has SHA-256
`c07eeffc48301dd6a2c5e066e554df0f257a4e760e2cb7928844f1896dd522fc`;
the containing file is
`37615cdf2b17e6c21329da2c1bd293493ab9fb563cbdce37e811049b618c263a`.
The failed response's old_lines arrays occupied 873 JSON bytes in total, out of a
4,488-character response. Removing that field does not predict tokenizer counts,
latency, response completeness or success. Whole-file replacement can enlarge
new_lines and risks unrelated changes; independent diff review remains necessary.

Measurements are retained in
`evaluations/runs/selected_region_design_measurements.json`. No requests ran and
no previous report or candidate was modified. This documentation-only milestone
does not add regression results. Existing 30/30 focused prompt tests are separate.

## Required deterministic prototype tests before live consideration

- Correct unique region replacement in one/two-file disposable Git tasks.
- Exact preservation of prefix/suffix bytes, blanks and trailing newline cases.
- Unknown/cross-session IDs, tampered manifests, stale source and replays.
- Invalid schemas, duplicate keys/IDs, extra filename/hash fields and mixed modes.
- Unauthorized/read-only paths, traversal, links and file-size restrictions.
- Ambiguous or empty targets; no-op changes; budgets and atomic mixed-batch failure.
- Interrupted validation/writes, partial temporary staging and guaranteed cleanup.
- Independent final-source/test integration review and legacy protocol rejection.
- Confirm all recovery/report loading is data-only and grants no execution.

Recommended next step: a small offline-only pure-resolution prototype using mocked
documents, followed by disposable Git tests. It must not integrate live generation
or source application. Review that concrete result before considering a live trial.

## Implemented offline prototype

`selected_regions.prepare_regions(request, contents, source_snapshot, selections)`
returns a one-use `RegionSession`. Selections are dictionaries with exactly
filename, start_line and end_line. They must cover all required changed files.
`view()` returns copied manifest data; mutating it changes no live binding.
`resolve(response, current_contents=..., current_snapshot=...)` accepts only the
new strict v3 document and returns a filename-to-resulting-text dictionary after
existing exact replacement validation. It never writes that dictionary anywhere.
Offsets index decoded characters; hashes bind UTF-8 bytes, including Unicode text.
CR in selected lines is rejected by existing v2 line rules, never normalized.

`report()` exposes consumed state, budget charges, validation errors, resolved
paths and missing required files. Even a resolved result has task_complete=false,
staging_performed=false, application_authorized=false and execution_authorized=false.
`cancel()` consumes the handle. Resolution success/failure consumes it before
validation; lock-protected repeated/concurrent attempts cannot resolve twice.
There is no constructor from JSON, resume, apply, staging or model API. As with
the audit prototype, private Python attributes are not a security boundary against
malicious same-process code.

Important trust boundary: this module does no filesystem access. A supplied
snapshot must originate from existing guarded Git/source inspection by the trusted
caller. Shape/hash checks do not authenticate or independently refresh that input.
The prototype therefore does not itself prove link/root safety, current repository
identity, fresh source observation or cleanup. Disposable Git tests explicitly
use MultiFileTask and fresh source snapshots for these responsibilities. Any
future production adapter must do the same, verify ownership/cleanup, preserve
complete evidence and undergo separate review before live integration.

All proposals in tests are trusted fixtures; no prior rejected proposal was
reconstructed. The final focused run passed 37/37 tests in 10.125 seconds:
20 resolver tests (including four controlled real-Git tests) and 17 unchanged v2
line-parser compatibility tests. Cases cover exact boundaries/newlines, Unicode,
CR rejection, authorization, replay, manifest tampering, budget/size limits,
mixed-invalid batch rejection, concurrency, stale source, partial temporary writes
and failed static validation. Initial 18/18 is superseded by this overlapping
final run, not additional unique coverage. No full regression run is claimed.

Evidence: `evaluations/runs/selected_regions_final_readiness.json` and
`selected_regions_final_tests.log`. No live requests, candidate execution, source
application, default-model changes or Docker-policy changes occurred. Next safe
step is reviewing a concrete offline preview with owner-selected Task Manager
regions, not immediately rerunning Qwen3. Live integration remains unavailable.
