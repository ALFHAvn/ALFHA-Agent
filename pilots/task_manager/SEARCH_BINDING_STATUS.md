# Assisted search draft: offline validation binding complete

Subsequent separately approved runtime outcome: 17/17 jobs and 18/18 CLI calls
passed after all 11 fresh probes. See SEARCH_FUNCTIONAL_RESULTS.md for evidence,
limits and expired authorization. The preparation record below remains historical.

Implemented after separate offline-only approval of SEARCH_ASSISTED_REVIEW.md at
b896e8f. No model request, candidate execution, native Docker probe or source
application occurred. This remains assisted delivery work, not independent model
completion: the original two model outputs still violate the list-only contract.

## Exact boundary

Module: evaluations/task_manager_search_profile.py.
Profile: reviewed-task-manager-search-assisted-v1.

| Accepted file | SHA256 |
| --- | --- |
| main.py, model proposal plus one explicit Codex deletion | ec8f4eadbb8b00605b692db384010c8cefb339e89bedf5643a791f924d3770de |
| storage.py, unchanged reviewed helper | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |

Only these exact files/bytes and fixed case inputs are accepted. Extra/missing
files, either failed model output, changed hashes, altered argv/fixtures, unknown
cases, changed profile/program/image or execution_authorized=true fail closed.
The native execute entrypoint always returns blocked. Saved job/approval fields
confer no runtime authority or permission to apply source changes.

The existing CLI worker file, pending/CLI/storage profiles, filesystem audit and
general Python policy were not changed. The new binding pins their source and
worker identities. Its materialized worker changes only the approved main hash
and profile identifier; the fixed input-only function is separately injected.
No expected output, UUID regex or grading logic is sent to the candidate.

Existing strict pending grading is retained for all fixed-output cases. A narrow
host-only add oracle requires a lowercase 32-hex ID in exact Added output, the same
ID in persisted data, exactly one new task and all original data/order preserved.
Type-aware JSON comparison rejects extra/missing fields and boolean/integer
substitution. The regex is fixed in byte-pinned trusted acceptance, not supplied
by model output. Transport, current isolation identity, inspection, output and
cleanup verification remain prerequisites; candidate pass flags are not trusted.

Search/pending IDs are namespaced to avoid collisions without modifying original
fixture files. No general case registry, runtime-global patching, arbitrary source
loader, new worker/import/method permissions or execution enable switch was added.
Existing per-container scratch and fixed --file injection remain the only file
scope; host paths, mounts, credentials, Docker socket, network and subprocesses
remain unavailable under the unchanged isolation/audit rules.

## Actual offline verification

Final run: **121/121 focused trusted/mock regressions passed**, including thirteen
new binding tests and existing pending, CLI, storage, focused-model, Coder-storage,
execution-backend and transport checks. Not a full-suite result.

Tests cover all 17 cases/18 synthetic observations, immutable exact hashes, rejected
original model output and extra paths, case/reference/worker drift, changed/partial
jobs and programs, UUID/output/storage mismatches, dropped/reordered/altered data,
listing-byte preservation, malformed/forged/partial results, runtime-vs-assertion
classification, missing isolation, unsafe inspection, timeout/output/cleanup
failures, canonical worker/module rejection and disabled native execution.
An early negative test failed in fixture case lookup before reaching the validator;
the fixture was corrected, and final tests verify unknown case IDs are rejected.

Exact real draft snapshots were rechecked against the reviewed packet; all six
protected source repositories match and temporary staging is empty. No candidate
or container program was imported/executed. Programs parse as Python data. Old
fixtures/profiles and default Qwen3/six-operation settings remain unchanged.
Evidence under evaluations/runs/: search_binding_tests.log,
search_binding_test_status.json and search_binding_readiness.json.

## Proposed separate execution scope

Frozen packet: evaluations/runs/search_assisted_execution_review.json.
Packet SHA256:
`08ad6b6d2301511101e6be5ba6cfb41b91a954541009a7b6713bf5f4c30eae73`.
Profile SHA256:
`36bb80465ae284e0a27b2672fb336888d6d872f24bb70dd3d8c38d1efd548a2f`.
All 17 complete jobs/programs are frozen in the packet; maximum program size
16,092 UTF-8 bytes, within the existing transport limit.

Exactly **17 Docker-only jobs, 18 direct CLI calls**, no retries:

- Nine search/add jobs: mixed-case title-only search, search AND pending, literal
  query spaces, empty query, no match, empty storage, absent storage, invalid shape,
  preserved add with UUID-to-storage consistency.
- Eight unchanged pending-list jobs/nine calls: mixed pending, plain list,
  all-completed, empty/absent storage, malformed JSON, invalid shape and
  complete-then-pending.

No model generation, generated unittest, CLI subprocess launch, other candidate,
source application or new permission is included. This tests the assisted draft
only, not the original failed candidates. Literal root-option scope remains
statically inspected; the cases do not cover every invalid argument permutation.

Before execution require separate approval, fresh Docker host readiness (2 GiB
RAM/4 GiB commit), exact hashes/image and definitive empty container inventory,
all eleven fresh mandatory probes, and runtime verification before/after each job.
Preserve pinned image, network-none/non-root/read-only, capability/seccomp, CPU1,
memory256 MiB/PID16/wall2 s/tmpfs1 MiB/output64 KiB limits. Native transport owns
workload exclusion; do not nest an outer guard. Stop immediately on mandatory
failure and preserve original typed verification evidence, not replayed JSON.

Expire execution authorization on completion/abort, verify cleanup and original
source integrity, and keep default execute blocked. No current Docker readiness,
native-security or functional success is claimed from mocks. The new add path
and assisted draft remain unexecuted. Any later success must credit the model
plus Codex repair, not independent ALFHA completion. Source application needs its
own later reviewed approval.
