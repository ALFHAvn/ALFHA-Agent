# Qwen3 pending-list candidate: functional evaluation passed

2026-10-26 (Asia/Saigon), one newly approved attempt from `6dfd8fa` using the
unchanged packet originally prepared at `e6b33d2`.

**11/11 fresh mandatory probes passed; 8/8 candidate jobs and 9/9 predefined CLI
calls passed independent in-process host grading.** No candidate job was retried.
No coding, infrastructure, runtime-verification or isolation failure was recorded.

## Per-job and per-call outcomes

| Fixed job | Calls / direct return codes | Actual graded outcome |
|---|---|---|
| mixed_pending | 1 / 0 | Passed: b then c only; original title spaces/output/order and storage bytes preserved |
| plain_list | 1 / 0 | Passed: b/a/c, correct incomplete/completed markers, unchanged bytes |
| all_completed | 1 / 0 | Passed: empty stdout and unchanged file |
| empty_storage | 1 / 0 | Passed: empty stdout and original whitespace bytes preserved |
| absent_storage | 1 / 0 | Passed: empty stdout; no storage file created |
| malformed_json | 1 / 2 | Passed: exact reviewed JSON error text and invalid bytes preserved |
| invalid_shape | 1 / 2 | Passed: exact shape-error text and invalid bytes preserved |
| complete_then_pending | 2 / 0, 0 | Both passed: `Completed: b`, then only c pending; updated state and unrelated fields/order preserved |

Every call had empty stderr and no runtime exception. Expected direct CLI return
code 2 is handled invalid-input behavior, not a failure. All eight worker containers
exited zero, were removed and were verified absent. Each call's stdout, return
code and storage observations are retained in the raw report and concise summary.
Expected results and grading stayed outside candidate control.

## Exact evaluated source and fixed scope

Qwen3-generated main.py SHA256:
`f2478a5f77f6d505c1f2d6e25c298fbdf6d0266a5370b31a69b23402da4e654e`.

Existing reviewed storage.py SHA256:
`0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02`.

The main implementation was generated independently through the function-focused
request; it was not replaced with the hand-authored fallback. It builds on the
existing storage API. The exact preserved bytes were evaluated without repair.
No legacy candidate, candidate-written tests, shell CLI launch or packaging ran.

Packet SHA256 remains
`dc0d251c13d2ea46d01fbb7253a9c46b6fbe2e0306ecab579c18f79b51fd126c`;
case manifest remains
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`.
Neither expected outputs nor source/worker/profile/image restrictions changed.

## Verification, resources and closure

Fresh actual probes covered calculation, timeout, network/host-file denial,
memory/CPU/PID/output limits, read-only/non-root restrictions, unsafe configuration
rejection and cleanup. The pinned image and strict effective container policy
verified before execution. Per-job pre/post runtime identities and transport
inspection/exit/output/cleanup evidence matched; no missing evidence was waived.

The newly approved invocation correctly selected the existing controlled-Docker
host screen: **2 GiB available RAM / 4 GiB commit headroom**. All nine readiness
checks (initial plus each job) passed and their class/thresholds were verified
afterward. The separate Qwen3 generation screen remains **4 GiB / 10 GiB**;
neither profile's numbers changed. The prior aborted attempt and its stricter
screen deviation remain preserved separately, not relabeled or resumed.

Authorization expired, authorization_active=false, default profile execute still
returns blocked. A definitive final Docker inventory after regressions was empty;
temporary Git staging was empty. All four protected project snapshots and the
frozen packet/profile identities remained unchanged. Nothing was applied to a
source repository or executed natively on Windows; no new model request ran.

Resource-gated post-run focused regressions passed **99/99** with mocks/trusted
fixtures, without additional native Docker jobs or candidate execution. This was
not a full regression-suite run. Production code and security policy did not change.

## Comparison and meaning

The hand-authored reference previously passed the same 8/8 jobs and 9/9 calls; it
was not rerun. This model candidate **matched that fixed functional acceptance**.
Both used the same child-container restrictions and the established Docker host
resource class. Historical evidence remains intact.

This demonstrates one useful controlled coding result: requirements/context,
model-generated isolated edits, independent static review and separately approved
functional testing of a complete pending-list implementation. It does not prove
general or repeatable coding reliability, autonomous test authorship/debugging,
full-project generation or correctness outside these fixed cases. The older
runtime-verification anomaly remains unexplained; no recurrence was observed here.

## Preserved evidence

Local ignored files in `evaluations/runs/`:

- `focused_pending_dockerhost_result.json`: complete 31,198,892-byte native probe,
  runtime, transport, per-job/per-call and in-process grading evidence; SHA256
  `6a8012d46ca07b68df9cc5f431a18ce31be0276d3d26e9957d0c85a662f97dcb`.
- `focused_pending_dockerhost_summary.json`: per-call results and reference
  comparison; SHA256
  `ddeb2846253f65e51d4b3f85da52c7e88e1bf0d6ce63b2a731166687d50412f6`.
- `focused_pending_dockerhost_consumed.json`, `_post_readiness.json`,
  `_post_regressions.log`, `_post_status.json`, `_final_integrity.json`:
  one-use scope, real test results and final closure.

Grades were computed from original typed runtime evidence **before** serialization.
Saved JSON was not normalized/regraded into a runtime pass or accepted as authority;
the known tuple-type replay limitation is not silently bypassed.

Next offline priority: one narrow persistence implementation task with a complete
function context and existing trusted storage expectations. This targets the known
missing-save failure beyond pure listing logic. Prepare the request offline; any
new generation, candidate execution or delivery still needs separate approval.
Keep function-focused presentation opt-in and do not add another execution framework.
