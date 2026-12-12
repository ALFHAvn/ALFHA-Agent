# Offline decision: region IDs solve targeting, not the pending-list feature

2026-10-26. No live generation, proposal conversion, candidate execution or source
application was authorized or performed in this investigation.

## Confirmed findings

The failed version 2 response supplied a four-space `if` target where the source
has an eight-space `elif` inside `try`. Exact matching correctly rejected it. The
existing selected-regions version 3 interface retains old source controller-side;
the response schema contains only `operation`, `region_id` and `new_lines`.
Therefore that interface removes this specific requirement to reproduce old source.
It does not relax exact matching: the resolver binds the ID to observed source
hashes, offsets, scope and a one-use session, then reuses atomic edit validation.

The other confirmed defects are independent: no --pending parser registration,
printing completed tasks in the pending branch, invalid test syntax, changed
baseline test behavior, undefined names, title/ID confusion and wrong expectations.
Region IDs do not check or repair these. The historical response was not converted,
resolved, staged or credited with success. It remains a failed response.

## Existing interface prepared, offline only

Using the exact same task request, permissions, source commit and four verified
baseline snapshots, an offline handle selected:

- main.py lines **8–33**: the existing whole main(argv) function, including parser
  and command branches. Module imports and module guard remain outside the region.
- test_storage.py lines **1–68**: the existing whole test module, including imports,
  setup, six tests and guard. A replacement would have to preserve them and append
  meaningful tests; IDs confer no semantic approval.

storage.py and README.md stay read-only. Six operations, bounded-direct settings,
180-second timeout, source checks, resource checks and strict completion remain
unchanged. No source permission expanded. Region construction/preview never invokes
the gated generation prompt or transport. The handle was cancelled and consumed;
its saved IDs are not resumable authority. A future approved invocation would need
fresh guarded IDs and request verification, not loading this report as a grant.

The existing builder produced a 14,327-byte serialized request, versus 23,603 bytes
for the failed version 2 request (about 39% smaller). Message characters were
12,662 versus 21,674. These are offline byte/character counts, **not** token counts,
latency measurements or evidence of better coding quality. The different interface
also changes instructions/context formatting; it is not a single-variable causal
comparison. No instruction, controller, default setting or security policy changed.

Preserved ignored packet:
`evaluations/runs/task_manager_pending_region_offline_preparation.json`, SHA-256
`8e104154de9e9439755c86b4521643a5eba4429b0ca5a5ef23c45406837f07d7`.
It contains exact payload, normalized template, scope, hashes and requirement map,
with generation authorization explicitly false. `_cancelled.json` and
`_closure.json` preserve consumption and the independent unchanged-source check.
The cancel report intentionally has source_unchanged=null; the separate snapshot
comparison established unchanged source. Git staging inventory was empty.

## Practical next step

Do not immediately repeat the combined implementation-plus-test generation task.
First prepare a small owner-reviewed acceptance-test module as data, checking
filtering/order, plain-list compatibility, absent/invalid storage and byte
preservation. Then consider one implementation-only region request with tests
read-only, under separate live approval. This reduces simultaneous code/test
generation obligations and supplies an independent oracle. It does not establish
that Qwen3 can independently write tests or finish a feature, and the test module
must not execute without separate authorization. Reuse existing components; no
new benchmark framework or Docker policy expansion is needed at this point.

## Actual verification

67/67 existing selected-region, offline adapter, request-builder and mocked
generation-route regressions passed in 203.364 seconds under resource readiness.
No new full regression run or native model request. Log:
`evaluations/runs/task_manager_pending_region_offline_regressions.log`; readiness
samples are retained in `_readiness.json`. The tests cover stale state, invalid
IDs/schemas, one-use/budget enforcement, atomic staging/cleanup, bounded completion
and mock-transport confirmation checks. They establish existing interface behavior,
not improved performance on the pending-list task. No production code changed.
