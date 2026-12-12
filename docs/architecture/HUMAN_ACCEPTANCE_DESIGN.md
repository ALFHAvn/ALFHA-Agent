# Human acceptance boundary — design only

Status: application/execution authorization remains proposed and **not implemented**.
The audit-only review-decision prototype is described in [REVIEW_AUDIT.md](../usage/REVIEW_AUDIT.md); it
does not implement source application or authenticate approval. This document
grants no filesystem or execution permissions.

## Separate decisions

1. **Review acceptance:** the human inspected this exact artifact and recorded a
   decision about its usefulness/correctness. This does not apply files or run code.
2. **Application authorization:** a future separately reviewed workflow requests
   permission to apply an exact set of bytes to an exact source state, once.
3. **Execution authorization:** running candidate code/tests remains a separate
   decision with its existing isolation policy and fresh verification requirements.

Valid JSON, structural readiness, passing static checks and a matching generated
test contract cannot substitute for any human decision. The extra-space pilot
candidate demonstrates this boundary. A rejection must leave source untouched.

## Required artifact binding

A future review record should bind to a canonical manifest digest containing:

- Unique review/task identity and schema/prompt/profile versions.
- Explicit source repository identity and starting commit, plus the complete
  starting source snapshot (including dirty/untracked/ignored-state fingerprints).
- Exact authorized filenames/operations and all inspected context-file hashes.
- Before/after content hashes for each proposed changed file, plus combined diff
  hash and static/functional evidence identities and their limitations.
- Human decision, time and explicitly acknowledged unresolved requirements.

Candidate bytes and provenance must be retained in ALFHA-owned storage outside
the source repository. Never follow embedded source paths without the existing
root/link guards. Hash consistency is not authenticity: a self-edited report can
also contain consistent hashes. Human decisions must originate from the trusted
interactive channel, never from the model or a loaded report field.

## Proposed interaction

Display source identity, authorized paths, complete diff, independent assessment,
unknowns and artifact digest. Let the owner accept for review or reject, explicitly
showing that neither choice writes source or grants execution permission. Bind
the decision to the displayed bytes; any edited candidate requires a new review.
Store a new audit event rather than overwriting original model or test evidence.

If application is later implemented and separately approved, it must request a
distinct one-use in-memory authorization after revalidating the source and review
manifest. A saved decision is historical evidence, never a resumable permit.
Reopening, copying, crashing, restarting, or loading an acceptance record must not
recreate authority. Cancel, expiry, process exit, source change or a failed check
must invalidate the permit. No automatic source commits, resets, cleans or pushes.

## Unresolved implementation blockers for source application

- An immediate snapshot check followed by file copying has a race. Cooperative
  repository locks alone do not exclude editors or external Git commands.
- Cross-file replacement is not an OS transaction. A reviewed design must handle
  partial-write failures, concurrent edits, recovery and user-data preservation
  without rolling back over newly changed user files.
- Initial application scope should be existing, explicitly authorized text files
  only. Creation/deletion, links/junctions, aliases, binary files and Git-control
  files need separate review; no implicit expansion from staging permissions.
- Windows handle/share semantics and replacement behavior need controlled real-Git
  tests in disposable repositories before claiming concurrency protections.
- Local identity and tamper-resistance need an explicit threat model. Neither a
  typed username nor a JSON `approved` field authenticates a human decision.

Do not implement real-project application until these choices and tests have been
reviewed separately. Fail closed if the required source identity, exclusivity or
recovery guarantees cannot be established. No destructive host tests are needed.

## Safe next milestone

Review this specification and, if useful, prototype **audit-only** acceptance and
rejection on disposable artifacts with mocked inputs. It must still have no apply
or execution API and must reject stale/tampered/replayed artifacts. That prototype
would not authorize later source application. Do not run new live generation to
validate a design that can be tested deterministically.
