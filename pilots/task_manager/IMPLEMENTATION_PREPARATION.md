# Frozen implementation-only request — awaiting approval

Prepared offline at implementation commit `4c64df0` on 2026-10-25.
Exact artifact: `evaluations/runs/task_manager_implementation_preparation.json`.

- Plan SHA256: `96291cd13b021554b3d1674bf95b4bcdf031be4b50ad9b4c8fe8dd9e3620d7cb`
- Normalized template SHA256: `de4b4a26db88a0e97caf00acc7b4bba6354ab6dcf47ce84feb5d8ba70f9261c6`

## Proposed generation scope

Exactly one local `qwen3:4b` request, no retries, through the existing one-use gate.
Use bounded-direct (`think=false`, 4096 output-token cap), the opt-in scope example,
180-second HTTP-operation timeout, strict v3 JSON and the six-operation ceiling.
No default model/profile change. Expected model digest:
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
This historical binding is not a fresh availability check; API/model identity,
memory/workload readiness, request integrity and source checks remain mandatory
before any separately approved dispatch.

Read the same four original Task Manager files. Only `storage.py` may be modified,
and only its selected whole function (lines 55–61) is exposed as an editable region.
`main.py`, `test_storage.py` and `README.md` are read-only. No new/deleted files,
source application, candidate execution or permission expansion. Fresh region IDs
may differ, but all other normalized template fields must match. Only one distinct
editable region exists; the six-operation ceiling does not permit repeated edits
or edits to other files.

Implement the original completion behavior: exact ID, completed-only mutation,
preserved data/order, persistence through existing JSON helpers, True for found
and repeated completion, False for missing IDs without writes, and unchanged
invalid-storage error behavior. Preserve the top-level API. Test authoring is
explicitly deferred, despite the README describing the larger two-file pilot.
No prior candidate, correction feedback or reference solution is installed or
included as a new hidden criterion. Original source remains the baseline.

## Verified preparation

An exact template comparison against the previous scope-example plan checked
that only the phase description, test read-only permission, required-file list
and removal of the test region/schema ID changed. System instructions, settings,
source snapshot and all four source/fixture hashes stayed unchanged.

Serialized request: 15,355 bytes; schema 606 bytes; message text 13,705 characters.
Tokenizer count, runtime impact and coding benefit are unknown. The existing
payload/context bounds, timeout and output cap remain unchanged.

The offline handle was cancelled without a generation confirmation. Its source
flag is unknown by design; a separate snapshot/content observation confirmed
unchanged source. Zero model requests and candidate jobs occurred. Preparation
creates no grant or persistent live authorization.

No production code changed in this documentation/preparation step, so the full
regression suite was not rerun. The immediately preceding narrower-scope milestone
passed 37/37 focused tests, including valid one-file staging and atomic rejection
of an attempted read-only test edit. That historical test result is not a new run.
This preview passed its fresh scope/template/hash/source/cleanup assertions.

## Post-attempt requirements

Preserve exact messages, response/completion/timing metadata, rejected actions,
candidate snapshots/hashes and diff. Independently inspect AST/public scope,
persistence, booleans, exact ID handling, errors and data preservation. Confirm
all read-only files unchanged, original source integrity, grant expiry and cleanup.
Run appropriate resource-gated regressions afterward. Structural readiness is not
implementation correctness or combined-task success; no candidate execution or
test authoring is authorized by the proposed generation approval. Phase B remains
a separate reviewed decision, with no automatic chain or source application.
