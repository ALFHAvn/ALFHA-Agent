# Assisted search: controlled functional result

One separately approved invocation against the binding at c4b1c32 completed on
2026-10-27. **17/17 jobs and 18/18 predefined direct CLI calls passed.** No retry,
model request, source application or native Windows candidate execution occurred.

This is an **assisted implementation**, not an independently completed ALFHA
feature. Both original Coder attempts registered --search globally as well as on
list and failed the unchanged static contract. Codex removed exactly the global
registration from the second proposal; that separate draft is what passed here.

## Identities and evidence

- main.py: ec8f4eadbb8b00605b692db384010c8cefb339e89bedf5643a791f924d3770de
- storage.py: 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02
- Frozen execution packet: evaluations/runs/search_assisted_execution_review.json
  (08ad6b6d2301511101e6be5ba6cfb41b91a954541009a7b6713bf5f4c30eae73).
- Full runtime report: evaluations/runs/search_assisted_docker_result.json
  (2fedcd87a224f72533e343c80a976060e044d9341ef89048d99b09028c9d49a9).
- One-use claim: evaluations/runs/search_assisted_docker_consumed.json.
- Post-test integrity: evaluations/runs/search_assisted_post_integrity.json.

The report retains frozen jobs, per-call stdout/stderr/return code/storage bytes,
host grading, probe evidence, current isolation before/after each job, raw transport
audit, source snapshots and cleanup results. Reports/candidates remain ignored
local evidence; this document does not replace them.

## Per-job and per-call outcomes

| Fixed case | CLI calls passed | Job |
| --- | --- | --- |
| search:mixed_case_title_only | 1/1 | passed |
| search:search_and_pending | 1/1 | passed |
| search:query_spaces_are_literal | 1/1 | passed |
| search:empty_query_matches_all | 1/1 | passed |
| search:no_match | 1/1 | passed |
| search:empty_storage | 1/1 | passed |
| search:absent_storage | 1/1 | passed |
| search:invalid_shape | 1/1 | passed |
| search:preserve_add | 1/1 | passed |
| pending:mixed_pending | 1/1 | passed |
| pending:plain_list | 1/1 | passed |
| pending:all_completed | 1/1 | passed |
| pending:empty_storage | 1/1 | passed |
| pending:absent_storage | 1/1 | passed |
| pending:malformed_json | 1/1 | passed |
| pending:invalid_shape | 1/1 | passed |
| pending:complete_then_pending | 2/2: complete passed; pending list passed | passed |

All calls were observed and independently graded; none were unexecuted. No
implementation assertion, candidate runtime, policy/protocol, infrastructure or
isolation-verification failure was recorded. Policy accepted only the frozen exact
sources/programs/inputs. Expected outcomes and UUID consistency grading stayed on
the host. Listing cases checked unchanged storage bytes; the add case checked
output/persisted UUID consistency and preservation of pre-existing task data.

## Readiness, isolation and final checks

Docker-host thresholds remained 2 GiB RAM / 4 GiB commit headroom, checked before
probes and before every job. Initial samples had about 4.52 GiB RAM available and
17.91-17.95 GiB commit headroom. Snapshots do not establish sustained stability.

All **11 fresh mandatory probes passed with actual runtime evidence** before any
candidate dispatch: calculation, wall timeout, network denial, host-file denial,
memory, CPU, PID, read-only/non-root, output limit, unsafe configuration rejection
and cleanup. The approved digest-pinned image and unchanged container policy were
verified. Current identity/isolation checks passed before and after every job;
native transport owned workload exclusion without a nested outer lock.

The one-use runner expired authorization in its finalizer. The profile's default
execute entrypoint is still blocked. Definitive Docker inventory was empty after
execution and again after regressions. Temporary staging was empty; all six
protected repositories, frozen packet, fixtures, snapshots and profile identities
were unchanged. No files were applied to the disposable project or other sources.

After a fresh resource gate, **121/121 focused trusted/mock regressions passed**
(zero failures/errors). Logs: evaluations/runs/search_assisted_post_tests.log,
search_assisted_post_tests.json and search_assisted_post_readiness.json. This is
not a full-suite run. No extra candidate execution occurred during regressions.

## Capability and next decision

The assisted draft has demonstrated the fixed search behavior plus pending/add/
complete regressions under Docker. Generated unittest modules, every invalid CLI
argument permutation, save failures and arbitrary projects were not tested. The
historical intermittent runtime-verification anomaly remains unexplained; no
recurrence was recorded here.

Do not repeat this benchmark or prompt again on the same failure. The coding-quality
lesson is explicit command ownership: a list-only flag belongs to list_parser,
not the root parser. Existing AST review already identifies duplicate root/child
registration; future implementation reviews should check that semantic contract
alongside valid edits, all required definitions and behavior before execution.

Next practical delivery work is an exact-byte, reversible review for main.py in
the clean disposable task-manager-search-pilot only. Original projects remain
untouched; any application needs separate approval. No new execution infrastructure
or broader model-reliability claim follows from this assisted success.
