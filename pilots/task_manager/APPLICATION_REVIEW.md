# Task Manager: minimal storage-only delivery approval

Prepared 2026-10-25 from ALFHA commit `ee0d4be`. **Not applied or authorized.**
This is a supervised, one-project delivery procedure, not an automatic source
application feature. No candidate execution or new execution permission is proposed.

## Exact delivery scope

Target repository: `[local path redacted]`.
Baseline HEAD: `a1453bb25c4029892d9eae7a5b6832f79afc8838`.
Modify **only `storage.py`**, replacing the unfinished `complete_task` function
with the exact reviewed hand-authored implementation. Keep every other byte in
that file as reviewed; do not fix its now-outdated module description in this delivery.
No source commit, branch change, dependency installation, task-data write or code
execution is included. Leave the result as an inspectable uncommitted change.

| Storage bytes | SHA256 |
| --- | --- |
| Original | `37615cdf2b17e6c21329da2c1bd293493ab9fb563cbdce37e811049b618c263a` |
| Reviewed delivery | `0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02` |

The implementation loads tasks, finds an exact case-sensitive ID, sets only its
completed flag, saves through the existing JSON helper, then returns True.
It returns False without saving for missing IDs. Invalid-storage exceptions
propagate. The full source with this change passed **9/9 Docker cases, 11 calls**:
completion, repeat, already-complete, missing, case-sensitive, empty, absent,
invalid JSON and invalid shape. See [FUNCTIONAL_RESULTS.md](FUNCTIONAL_RESULTS.md).
It is not code independently completed by Qwen3.

**Do not deliver `test_storage.py` in this scope.** The separately drafted six new
tests and six preserved baseline tests have not executed. Its proposed hash is
`4cdfbc07918b18a9ee66dceb4bb3d37a18d82b127e137f7fb0989717b2ce010c`;
this is not the hash of the unchanged original test file. `main.py` and `README.md`
also remain untouched. The CLI already calls complete_task but has not been
executed against this candidate. Passing storage cases does not prove CLI or
unittest integration. Original tests will not gain completion coverage here.

## Fresh preparation evidence

Data-only packet: `evaluations/runs/task_manager_application/`:

- `preparation.json`: source pins, HEAD, Git cleanliness, path/link checks and scope.
- `storage.before.bin`: exact original bytes, independently matching `HEAD:storage.py`.
- `storage.reviewed.bin`: exact tested delivery bytes, matching the approved hash.

Both binary-named data files were written exclusively and read back; neither was
executed. All four original source files matched their tracked pilot fixtures and
the preserved source pins. Source inventory contains only `.git` and the four
expected files; no task data exists. Git is clean. Every ancestor and each source
file was checked for symlink/reparse attributes; no link was found. Source files
are ordinary files, Git mode 100644, LF line endings. Read-only ACL inspection
reported owner `ALFHA\ALFHAvn`, inherited Modify access for Authenticated Users and
no ReadOnly attribute on storage.py. No write test or ACL change was performed;
effective write availability must still be checked at delivery time.

AST comparison verified that everything outside complete_task is unchanged.
Full functional evidence still hashes to
`4b24eba2a6151fb4e83d00676d9ed9c26c31a6af81bdf572e9bf713a4d430898`.
Preserved evidence and the earlier combined diff have not been rewritten.
These observations are a preparation snapshot, not a future authorization.

## Proposed supervised application procedure — approval required

1. Obtain explicit approval for this storage-only byte transition and one owned
   same-directory temporary replacement file. Ask the user to keep this disposable
   project quiescent during delivery; do not stop applications automatically.
2. Recheck repository identity/HEAD, full clean status, all four exact original
   hashes, approved packet hashes, ancestor/file reparse attributes, ordinary-file
   status and ACL/attributes. Abort on missing evidence, changed source, unexpected
   files or permissions. Do not expand scope or normalize text.
3. Preserve the verified before bytes plus current ACL/attributes in an exclusively
   created, ALFHA-owned delivery record outside the source repository. Confirm
   backup readback and candidate hash. The already prepared before.bin and Git
   blob are independent recovery references; neither substitutes for fresh checks.
4. Prepare the exact candidate bytes in one exclusive temporary sibling of
   storage.py; flush and read back. Preserve the original file's permissions and
   attributes rather than introducing broader access. Recheck original hashes,
   HEAD and status immediately before a Windows atomic file replacement. Abort
   rather than fall back to a broad copy, Git reset, clean or forced overwrite.
   This temporary-file operation is proposed, **not yet implemented or exercised**.
5. Read back the result: candidate hash must match, only storage.py may differ,
   all other source/fixture hashes and HEAD must match, and ACL/attributes must be
   preserved. Save the final single-file Git diff and before/after observations.
   Remove only the specifically owned temporary file if still present and verified.
   Do not execute Python, tests or CLI, create a source commit, or grant execution.
6. On any inconsistency, stop and preserve evidence. Do not automatically restore
   over unknown data or retry application. Report the actual source state.

Prechecks cannot prevent an uncooperative editor changing a file between check
and replacement. A cooperative ALFHA lock alone is insufficient. This limited
supervised procedure requires a quiescent project and immediate checks; it is not
a concurrency-safe general application controller. If quiescence cannot be
established, keep delivery blocked.

## Rollback readiness and boundary

Exact original bytes are present in the readback-verified backup and the unchanged
source repository's starting commit. Rollback needs a separate explicit decision:
recheck repository identity and permissions; restore **only storage.py**, only if
its current bytes still equal the delivered candidate. Verify the original hash,
other file hashes and unchanged HEAD afterward. If the file has subsequently
changed, stop; never overwrite that work. No reset, clean, deletion of user files,
history rewrite or forced Git operation is part of either procedure.

## Checks performed now and next decision

Only bounded Git inspection, hashing, AST comparison, path/ACL inspection and
data-packet readback ran. No regression suite was rerun for this documentation/data
preparation; the last focused result remains 74/74, with 9/9 real storage jobs and
11/11 probes from the separately approved completed run. No live generation,
candidate execution, source writes or staging creation occurred here.

Approve the **storage-only application scope above** before delivery work. This
does not approve the drafted tests, any code execution, a generic apply mechanism,
or further model requests. After delivery, prioritize the model's missing-save
failure using existing requirement/review feedback before proposing another
specifically justified, separately authorized live attempt.
