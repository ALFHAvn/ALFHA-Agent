# Requirements-to-review handoff

`coding_plan` is an offline aid for owner-authored acceptance requirements.
The default command validates the supplied mapping without opening project
source. The optional function range view inspects explicitly scoped Python
files. Both views reuse the existing request validation and six-operation
ceiling.

Prepare an owner-selected JSON document:

```json
{
  "request": {
    "description": "Mark an existing task completed and persist the result",
    "source_repository": "[local path redacted]",
    "authorized_files": {
      "storage.py": ["read", "modify"],
      "test_storage.py": ["read", "modify"],
      "main.py": ["read"]
    },
    "validation_requirements": {"static": true, "docker_execution": false}
  },
  "requirements": [
    {
      "id": "persistence",
      "description": "Find the exact ID, persist completion, preserve title and all unrelated task fields; missing IDs must not modify storage",
      "files": ["storage.py"],
      "verification": ["static_review", "functional_test"]
    },
    {
      "id": "tests",
      "description": "Cover successful completion, repeated completion, missing IDs and preservation of unrelated tasks",
      "files": ["test_storage.py"],
      "verification": ["static_review", "manual_review"]
    }
  ]
}
```

The example is illustrative, not authorization for that path or a new Task
Manager trial. Run:

```powershell
.venv\Scripts\python.exe -B -m coding_plan "[local path redacted]"
```

Output is JSON on stdout; the input file is never rewritten. Input is bounded
to 64 KiB, duplicate JSON keys are rejected, and every mutable file needs a
requirement mapping. Maximum twenty requirements, each with a unique ASCII ID,
description and unique authorized paths/verification methods. Unexpected fields
are rejected, including embedded approvals or completed-result claims.

Review this mapping before using the existing interactive workflow. It deliberately
does not insert text into model requests: frozen prompts and approvals remain
unchanged. The returned `request` preserves the existing request format. Neither
the plan nor its embedded request can authorize generation. Fresh source/link/Git
and resource checks still belong to the established workflow before any approved
generation. Do not pass this whole planning document as a coding request.

After generation, inspect the retained diff against every requirement and use
`review_report --summary`/`--diff` and explicitly selected supported diagnostics.
Mappings are owner assertions, not semantic validators. A requirement can still
be incomplete or wrong even when its files changed and syntax passed. Functional
checks remain unexecuted until separately approved under a supported Docker
profile; this module does not create one. Human review, execution and application
approvals remain separate. No plan loading, inspection or exit status grants them.

Validation: 101/101 focused planning/review regressions passed under resource
readiness, including four new test methods with positive/negative subcases.
No full-suite repeat, model request, candidate execution or source application.

## Finding whole-function ranges

```powershell
.venv\Scripts\python.exe -B -m coding_plan "[local path redacted]" --function-ranges
```

This view uses the existing resource and isolated Git inspection checks.
It lists undecorated, module-level Python functions in files marked
`read` and `modify`, including async functions. The output gives the
starting Git commit and a copyable `selection` for each function. Nested
functions, methods, decorated functions and read-only files are outside
the whole-function selection list.

Choose one function per changed file and copy its `selection` into the
`selections` array of a new [coding review task](CODING_REVIEW.md#1-write-an-explicit-task-file)
alongside the returned `request`. Run the normal coding review preview
to recheck the source before any separately approved generation. An empty
list means the file has no eligible whole-function ranges.

## Preparing a task from function names

If you already know the names, use `--select-function FILE FUNCTION` once
per file. This emits the ordinary coding review task JSON directly. Choose
a new path to save the task.

```powershell
$task = .venv\Scripts\python.exe -B -m coding_plan owner-plan.json --select-function window_clip.py clip_windows --select-function window_metrics.py summarize_usage
if ($LASTEXITCODE -eq 0) {
    $task | Set-Content -Encoding utf8 new-task.json
    .venv\Scripts\python.exe -B -m coding_review new-task.json
}
```

Each name must identify one undecorated module-level function in an explicitly
mutable Python file. Select every required changed file and at most six files.
The output preserves the supplied request and permissions and includes a
`source_binding` with the starting commit and authorized file hashes. Coding
review rejects stale bindings before showing a preview or asking for generation
confirmation. Regenerate the task when the commit or scoped files change.

## Reviewing a saved attempt against the plan

```powershell
.venv\Scripts\python.exe -B -m coding_plan "[local path redacted]" --report "[local path redacted]"
```

This reads only the two explicitly selected data files. It uses the established
bounded saved-report loader and requires the report's request to exactly match
the plan's request (including explicit optional fields). An unrelated report or
unscoped candidate snapshot is rejected. Candidate SHA-256 values are recomputed;
missing/mismatched candidates and missing inspection snapshots produce unknown
change status, never an inferred edit. The inspection snapshot is recorded data,
not an authenticated or freshly observed source baseline.

Each requirement receives per-file saved evidence and a next-review instruction.
Every requirement remains `not_verified`, even when all its files changed. Embedded
functional-pass and authorization claims are ignored. This is a review queue,
not an automated semantic acceptance engine or source-integrity check. Exit 0
means the mapping was produced, not that evidence is complete or a task passed.
Use the existing diff and selected diagnostics to review implementation details.
No automatic execution, repair, approval or resumption is introduced.

For a calculation that filters records, map its output and each eligibility
condition separately. During review, trace the data that reaches the final
calculation. A condition checked while building one list may be missing from
a second scan. Use a report-bound finding to record the exact line, the
missing condition, and the behavior to preserve. See the
[deadline example](../../pilots/deadline_summary/ELIGIBILITY_REVIEW.md).

104/104 focused planning/review tests passed after this addition, including exact
request mismatch, unscoped files, unknown evidence, ignored success/permission
claims and unchanged inputs. The previous full-suite result remains historical;
no full suite was repeated for this offline data-mapping change.
