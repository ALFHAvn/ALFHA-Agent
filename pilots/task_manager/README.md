# Disposable Task Manager pilot

This trusted baseline has working add/list commands and JSON persistence:

```powershell
python -B main.py --file tasks.json add "Buy milk"
python -B main.py --file tasks.json list
```

`complete ID` is already wired in the CLI, but its storage implementation is
deliberately unfinished. Baseline tests cover existing features only. Do not
mistake baseline success for completion support.

## Requested feature

Implement `complete_task(path, task_id)` in storage.py. IDs are exact,
case-sensitive strings. Find the existing ID and set only its `completed` flag
to True. Preserve title, unknown fields, unrelated tasks and list order. Persist
the change through the existing JSON storage helpers. Return True for a found
task, including an already completed task; repeated completion is idempotent.
Return False for a missing ID without modifying or creating storage. Propagate
existing storage errors; do not silently replace invalid JSON.

In test_storage.py retain the baseline tests and append deterministic unittest
coverage for successful persisted completion, repeated completion, missing IDs
(including absent storage), preservation of unrelated tasks/order/unknown fields,
and invalid-storage preservation. Tests must use temporary storage only.

ALFHA may read these four files, modify only storage.py and test_storage.py, and
must preserve existing public signatures. No new files, dependencies, CLI changes
or execution are authorized. Generated tests are review material until separately
approved. The source repository must remain unchanged; only isolated staging is
editable. This is a disposable pilot, not a deployed task application.
