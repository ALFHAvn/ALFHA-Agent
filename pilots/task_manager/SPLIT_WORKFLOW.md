# Smaller owner-reviewed workflow — offline preparation

Repeated two-file pilots produced applicable edits but failed implementation or
test requirements. The latest feedback request added save/import text while
regressing function scope and test syntax. Further full two-file live attempts
are paused. This preparation narrows the next task rather than changing the
model, protocol, validators or security architecture.

## Phase A: implementation review only

`implementation_request.json` is a separate explicit task specification. It keeps
the full completion behavior: exact ID matching, completed-only updates, preserved
fields/tasks/order, persisted JSON, True for found/repeated completion, False for
missing IDs without writes, and invalid-storage errors without overwriting bytes.

The caller supplies an absolute repository to
`task_manager_preparation.implementation_request(...)`. The authorized scope is:

| File | Operations |
| --- | --- |
| storage.py | read, modify |
| test_storage.py | read |
| main.py | read |
| README.md | read |

Only `storage.py` is required to change. `implementation_ranges(explicit_text)`
uses the original whole-function selection (currently 55–61). The test file has
no editable region. The existing strict v3 region schema exposes only authorized
IDs. No controller/interactive/default-model changes, permissions expansion,
automatic JSON repair or operation-budget increase is introduced.

The phase description explicitly says the README's larger test-authoring goal is
deferred. Original full-task fixtures and historical requests remain unchanged.
There is no in-place repair or installation of any failed model candidate.

Review the exact diff, AST/scope, persistence, data preservation and errors. A
valid proposal, preserved function or passing static checks do not prove behavior.
Existing baseline tests do not cover completion and are not executed or claimed
as new-feature validation. Keep all source application and execution disabled.

## Phase B: test authoring — design only

Proceed only after an implementation candidate has been independently reviewed.
A future task needs a new explicit source/context binding and separately reviewed
file permissions. It must not silently install the reviewed candidate into the
original source repository or convert review acceptance into application authority.
How to provide that exact reviewed implementation as isolated context must be
reviewed before implementing this handoff. No test-generation request or phase-B
API is supplied by this milestone.

Test authoring should then focus on temporary fixtures and persisted after-state
assertions, with implementation read-only, explicit baseline preservation, and
separate functional/execution authorization. The phase-A result alone cannot
satisfy the original combined task or authorize phase B.

## Offline verification and next decision

The deterministic test copies hand-authored baseline files into a disposable Git
repository and commits explicit LF bytes. A supplied reference response stages
one storage edit and leaves all three read-only files unchanged. A second supplied
response attempts to add a test-file region; the unchanged resolver rejects the
entire batch with no staged edits. Original source bytes and cleanup are checked.
These are controller fixtures, not model performance or candidate execution.

No live request is prepared or sent here. Next, review this narrower scope; only
then prepare one frozen implementation-only request with the existing opt-in scope
example and unchanged profile/timeout/budget. Any live generation still needs
separate approval. No two-phase automatic chain or retry is authorized.

Validation: 37/37 focused regressions passed in 34.484 seconds under resource
readiness checks. This includes narrower request/range tests, real-Git supplied
proposals and existing checklist/preservation coverage. Full suite not run.
Evidence: `evaluations/runs/task_manager_split_workflow_tests.log` and readiness
JSON. Original Task Manager fixture/source and historical candidate hashes remain
unchanged; no live request, candidate execution or original-source application ran.
