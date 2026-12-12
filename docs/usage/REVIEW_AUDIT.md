# Audit-only review decisions — prototype

This is an offline audit prototype with mocked-input tests, not source application or
an authenticated approval service. It is not connected to live generation.
Standard/bounded model settings, six-edit budget and execution policy are unchanged.

## Inputs and artifact

`review_audit.open_review(report, source_repository=..., authorized_files=...)`
requires the owner/caller to supply the exact source root and file scope explicitly.
It does not infer access permission from a saved report. The supplied scope must
match the report's validated request. Existing `MultiFileTask` Git/root/link/file
guards perform isolated inspection; that temporary staging is discarded.
The existing replacement-protocol schema also checks read/modify-only permissions
before observation; a modify-only or create/delete scope cannot imply source reads.

New interactive reports retain `starting_source_snapshot` after their source root
has passed existing guards. Opening an audit checks that snapshot and starting
commit against a fresh observation, compares all inspected bytes, checks retained
candidate hashes and requires read-only context to remain unchanged. Historical
reports without the full snapshot, or with unavailable sources, are rejected.
Do not backfill them from a current HEAD or reconstruct missing candidates.

A fresh ALFHA-owned temporary directory outside the source retains `artifact.json`,
with unique audit identity, source snapshot, owner scope, complete report and report
digest. Its SHA-256 binds to the exact stored bytes. Every view/record operation
checks ownership, directory identity, links and that digest. Size is bounded at
2 MB; artifacts are never truncated. Nothing writes the source repository.

## Review decision

The handle's `prompt(input_fn=..., emit=...)` displays the task, source/scope,
complete diff/candidate files, validation, unknowns and artifact digest, then requires:

1. `accept_for_review DIGEST` or `reject DIGEST`, using that exact displayed digest.
2. Nonempty bounded notes about the review and unresolved requirements.
3. The explicit acknowledgement `review-only`.

`cancel`, EOF or interruption grants nothing and consumes the session. A record
attempt consumes its one-use handle even when validation/persistence fails. A
fresh source observation and artifact recheck precede the event. Incomplete
structural artifacts may be rejected, not accepted. Acceptance is a review
judgment only; it never claims implementation correctness or passing execution.
Raw model reasoning and transport metadata are retained in the complete artifact,
not dumped into this prompt. Its displayed path permits independent inspection;
the confirmation digest still binds all artifact bytes.

The result is a new, exclusively created `decision.json`, binding the artifact,
report and observed-source digests to the decision and notes. Every event fixes
`application_authorized=false`, `execution_authorized=false`, `resumable=false`.
No model/report field can override these values. Caller-supplied identity is not
authenticated; the record says so. The underlying `record` API is for trusted
controller/caller integration, not a human-authentication primitive.

Repeated or competing record calls on one handle fail after the first attempt.
An existing/partial event is never overwritten. There is no load/resume/apply or
execution API. Loaded decision JSON cannot construct a live handle. Explicitly
starting a new review of a report creates a new audit identity/digest and requires
fresh owner input; the earlier displayed digest is not reusable for it.

## Limits and failure evidence

- Source state is an observation at decision time, **not** an exclusive lock or
  future-state guarantee. Existing snapshot limitations apply, including ignored
  inventory fingerprints rather than a full ignored-file content backup.
- Digest/ownership checks detect changes against this live handle; they do not
  authenticate a document's author or protect against arbitrary malicious local
  code with the user's process privileges. API-private construction is not a
  cryptographic security boundary.
- Exclusive file creation prevents API overwrite, but a write/fsync failure can
  leave partial or durability-uncertain evidence. The handle stays consumed, no
  successful result is returned, and no retry/resume interprets the file as a permit.
  No cross-file source transaction or Windows locking guarantee is claimed.
- Temporary audit storage is not permanent retention; external cleanup may remove
  it. It is intentionally retained by this API, including failure artifacts. A
  caller may copy it for evidence, but copying/reopening restores no authority.
- Starting a review can read source fingerprints via the existing Git conflict
  checks. Model context remains only the explicitly authorized source files;
  no additional content is sent to a model and this prototype makes no model calls.

The historical extra-space candidate remains untouched. This prototype does not
repair it, rerun it, or accept it on the owner's behalf. Tests use mocked human
decisions and model responses in disposable repositories only.

## Next integration boundary

[HUMAN_ACCEPTANCE_DESIGN.md](../architecture/HUMAN_ACCEPTANCE_DESIGN.md) remains the design for future application authorization,
with its concurrency and user-data-preservation blockers unresolved. Before any
source-write implementation, separately review its scope and failure recovery.
Audit acceptance cannot substitute for that approval. No new live benchmark is
needed to test this audit workflow.

## Actual verification — 2026-10-24

- Initial focused run: **64/64 passed in 247.449 seconds**, including the first
  nine audit tests and existing acceptance/interactive/pilot regressions.
- Expanded audit run: **13/13 passed in 160.248 seconds**, adding inside-source
  storage rejection, incomplete-artifact decisions, ownership tampering and
  competing calls. Final explicit-read-scope and prompt-presentation refinements
  each passed a separate targeted rerun. These runs overlap; no full-suite rerun
  or combined distinct-test total is claimed.
- A retained demonstration used trusted two-file fixture text and **mocked** human
  rejection input, not an actual owner decision. Source snapshots remained equal,
  staging was discarded, and the event denied application/execution/resume authority.
  No model calls, generated code/tests, Docker jobs or real-source edits occurred.

Ignored evidence: `evaluations/runs/review_audit_tests.log`,
`review_audit_final_tests.log`, `review_audit_scope_guard_test.log`,
`review_audit_prompt_test.log`, associated readiness files, and
`review_audit_demo/{artifact.json,decision.json,evidence.json}`. Demo copies are
evidence only, not handles or permits. Temporary demo source/audit directories are
retained for inspection; the API never deletes them. Test-only fixtures/evidence
are cleaned by the existing owned test teardown.

## Offline command

Explicitly select the saved report, absolute source root and every file's scope:

```powershell
.venv\Scripts\python.exe -B -m review_audit report.json --source [local path redacted] --modify module.py --read context.py
```

The scope must exactly match the report; duplicate or overlapping selections are
rejected. `--modify` means read/modify review scope, never permission to write the
source. Source inspection uses the existing guarded disposable staging mechanism.
The command uses the regression resource thresholds and serialized workload gate.
It displays the artifact and digest before asking for an exact review-only
decision, notes and acknowledgement. Cancellation retains the artifact without a
decision. Exit 0 means cancellation or a recorded audit, never task correctness
or permission; failures return 2. Artifacts remain in the printed temporary audit
directory, including after a later prompt failure. No apply, execute or resume
option exists.

Validation: 17/17 focused audit tests passed in 188.400 seconds, including four
new CLI tests for cancellation, duplicate/overlapping scope, stale sources and
resource rejection. No live model or generated code ran. The earlier invocation
stopped before tests because available RAM was 1.69 GiB (required 2 GiB); the
successful invocation passed all three readiness samples with about 6.66 GiB
available RAM and 13.56 GiB commit headroom. No `alfha-git-*` staging directories
remained after the suite. This is focused validation, not a full regression run.
Evidence: `evaluations/runs/review_audit_cli_tests.log` and
`evaluations/runs/review_audit_cli_readiness.json` (ignored local evidence).
