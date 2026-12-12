# Proposed everyday coding task: pending-task listing

Prepared 2026-10-26; **no live attempt authorized or executed**.

The completion/persistence feature is delivered. A small follow-on is useful:
`list --pending` should show remaining work without altering JSON storage. This
tests a normal CLI change with associated tests, rather than another persistence
repair prompt. It does not require changing the storage implementation.

## Baseline and scope

A new disposable repository was copied byte-for-byte from the delivered pilot:
`[local path redacted]`, commit
`c86a3d23af9c57a56f29ab50016380524f3ea7aa`. Its Git state is clean.
The original pilot retains its intentional storage.py change; it was not modified.
Historical baseline fixtures and all preserved model responses are unchanged.

| File | SHA-256 | Proposed scope |
| --- | --- | --- |
| main.py | 1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c | read, modify |
| test_storage.py | 40d89e899ef1c3565291d81e826ff80a902cf8e0690c49e879cf72728851f101 | read, modify |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 | read only |
| README.md | a347ad7baa50b19980fc704c2b0168867e675156e122e3d17339c1aed43998e1 | read only |

These are copied files, not a new candidate. The README/docstrings intentionally
retain historical baseline wording; they are not current functional evidence.
The delivered storage and CLI had prior Docker evidence. No new baseline tests
or programs were executed during this preparation.

## Exact request and acceptance

`pending_list_plan.json` holds the exact proposed description, requirement mapping
and file scope. No create/delete operations or dependencies. Both mutable files
must change; all existing imports, setup, six test methods and module guard must
be preserved. Necessary standard-library imports may be added for new tests.

Expected direct CLI observations for a later separately reviewed functional plan:

| Stored tasks | Command | Expected stdout | Return |
| --- | --- | --- | --- |
| b/B/False, a/A/True, c/C/False | list --pending | `[ ] b B\n[ ] c C\n` | 0 |
| same mixed tasks | list | `[ ] b B\n[x] a A\n[ ] c C\n` | 0 |
| a/A/True only | list --pending | empty | 0 |
| empty list | list --pending | empty | 0 |
| absent file | list --pending | empty; file remains absent | 0 |
| invalid JSON `{` | list --pending | existing JSON error behavior | 2 |
| invalid shape `{}` | list --pending | `Task storage must contain a JSON list\n` | 2 |

Existing files must remain byte-identical after every listing, including invalid
storage; no temporary output files. Error prose from JSON decoding is not fixed
across Python versions. No functional jobs are authorized by this table. Static
review will assess argument placement, filter/order/output, no writes, preserved
branches/signatures and meaningful appended tests. AST parsing and review cannot
prove these runtime outcomes. New test names are not prescribed; their assertions
must cover the stated behavior and avoid tautological or mocked-away logic.

## Proposed live scope, requiring separate approval

Exactly **one** Qwen3 4B request through existing review-only version 2
replace_lines workflow, bounded-direct profile (`think=false`, 4096 output tokens),
unchanged 180-second timeout and six-operation ceiling. No retry/corrective request,
code execution or source application. Standard/default settings remain unchanged.
Use the existing request/schema construction and resource/dependency/source checks,
not a new generation controller. Strict completion/schema/exact-match and atomic
staging checks remain mandatory. Stop on failed required checks.

Preserve exact request/response, timings, staged snapshots/hashes, diff and rejected
operations. Independently review requirements and baseline-test preservation, then
discard staging and verify all source hashes. A live result grants no execution
permission. Existing exact-hash Docker profiles reject this changed CLI; any future
functional check requires a separately reviewed scope and approval, not automatic
extension of those profiles. No need to build execution infrastructure now.

Preparation validation: the owner-plan validator accepted all three requirements
and retained generation authorization=False. 7/7 focused planning tests passed
under resource readiness. Final byte comparisons matched all four original/copy
files. The new baseline is clean; the original pilot still has only its intended
storage.py modification. No model request, project code, generated tests or Docker
job ran, and no temporary staging was created. The baseline repository is retained
as review material, not leaked staging.
