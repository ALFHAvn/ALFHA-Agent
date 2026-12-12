# Ordered capacity allocator: generated core passes static review

## Development question
Can Qwen3 correctly implement a small ordered-allocation computation when the
owner supplies read-only function boundaries, initial state and result formatting?
This avoids repeating the shipment correction loop. It tests a narrower capability,
not a claim that scaffolding caused improvement or solved whole-function reliability.
No prior allocate_capacity trial was found in tracked pilot/evaluation sources;
pretraining familiarity is unknown. Trusted mocked code is not model success.

## Exact scope and request
The exact task description is task.json. The complete normalized system/user
messages, strict schema and model settings are in
 evaluations/capacity_allocator_plan.json under template.normalized_payload.
Plan SHA256: 86d07cf30fcb167bfe62f1e45fd085e477d72876749e2e1f77d2456c95799497

- One qwen3:4b generation-only request; no retries or corrective dispatch.
- Only allocator.py line5 (the indented raise placeholder) is editable, inside
  disposable isolated staging. README is read-only. No additional files.
- Signature, allocations=[], remaining=demand, comment and final return remain
  outside the selected region. Whole-function reconstruction is neither required
  nor permitted. The model owns the loop/allocation/remaining-demand computation.
- Existing legacy plus selected-source presentation and implementation checklist;
  no controller/prompt-system changes. Checklist is untrusted, not acceptance.
- Bounded-direct think=false, output4096/context8192, temperature0, HTTP timeout180s,
  six-operation ceiling, strict line arrays and atomic validation unchanged.
- Existing source/model identity, same-context one-use confirmation, workload
  serialization and generation readiness4GiB RAM/10GiB commit remain mandatory.
  Stop on failed/unknown checks; do not retry or change thresholds.

## Independent acceptance
1. Preserve exact source outside selected line5 and the read-only README. No extra
   def, imports, early return, initialization/reset, printing or I/O inside selection.
2. One allocation per capacity in the original order, including zeros after demand
   is exhausted. Repeated capacities remain distinct positions.
3. Greedily fill each capacity up to remaining demand, with nonnegative integers;
   no allocation exceeds its capacity or remaining demand.
4. Remaining equals original demand minus total allocated; preserve excess demand.
5. Handle empty, zero-demand, zero-slot, exact-fit, excess, duplicate, unsorted and
   large-value cases correctly. Invalid input types/negative values are out of scope.
6. Preserve input; return fresh dictionary/list per call via supplied return contract.

acceptance.json contains twelve fixed args/expected results. Those host-owned
vectors are not sent to the model (the public task includes one illustrative
example). Evaluate JSON/applicability, exact byte-scope preservation, AST,
non-executing compilation, policy and each requirement separately. Compilation or
policy success is insufficient; static review may leave semantic claims unknown.
Full correctness requires all vectors plus input/freshness checks, not keyword
matching or the model checklist. Record full response, edits/rejections, candidate
hash, diff, timing/completion metadata, source integrity and staging cleanup.

## Execution boundary
No generated code or tests may run during this generation-only experiment.
The computation is expressible in the existing restricted AST subset, checked
using trusted mocked source only. The fixed Docker task registry does not recognize
this new function; it remains unsupported and default-denied. Do not alias a known
task ID. Only if a useful candidate is preserved should a minimal hash-bound
binding to existing worker/grading code be reviewed, with separate authorization
before candidate execution. No general executor, policy change or Docker addition
is part of preparation. No source application is authorized.

## Offline validation and next decision
62/62 focused mocked region/review/inventory tests passed; full suite not run.
Existing same-context frozen-plan verification passed without transport. Tests
verify a trusted computation-only mock preserves every scaffold byte and source,
and a mixed valid/unauthorized batch stages nothing. No mock code was invoked.
Source pilot is clean; staging empty; prior pilots/evidence preserved, including
the intentionally modified delivered Word Counter file.

Request approval for exactly one generation-only attempt under this plan.
Do not infer repeatable reliability from one result, nor count this owner-scaffolded
core as a complete independently authored function. If static completion fails,
diagnose the evidence before proposing any further restricted operation.

## Actual approved generation from 7cf810d

One Qwen3 request completed in11.000s, valid strict proposal, one applicable
region edit, no rejected operations, budget1/6. Frozen-plan/source/model/resource
and completion checks passed. Ollama: done=true/reason=stop, prompt1131tokens,
output524tokens, load3.6115463s, prompt0.443333s, generation6.784788s, thinking
characters0. First-token time unavailable; no timeout/truncation reported.

Independent AST parsing, non-executing compilation and existing restricted policy
accepted the candidate. Exact outside-region source and README are unchanged.
The code iterates original capacities, appends zero and continues after demand is
exhausted, otherwise appends min(remaining,capacity) and subtracts that amount.
All requested computations are supported by source inspection under the documented
nonnegative-integer domain. No input mutation, extra API/return, I/O or sorting is
visible. This is static review, not a functional pass: ZERO of twelve vectors ran,
and result/input identity/preservation observations have not been measured.

Candidate SHA256:
a5c2912d280fd9c6a2b8a76dc24d4c6ba3d30fb606bcfd8337d81cf5da801385
Native report SHA256:
4f17de9dd7ab5979e0eaa3f5576b011768ad209945a38dc2cd5a24f40875e99b

Complete evidence under evaluations/runs/capacity_allocator_* includes
live_result.json, live_consumed.json, live_console.log, native_report.json,
candidate_allocator.py.txt, response.json.txt, combined.diff,
independent_assessment.json and review.txt. Prior evidence remains untouched.
No retry, candidate invocation, Docker job or source application occurred.
Authorization expired, transport closed/expired, source snapshots matched and
Git staging was empty after generation. The model default/security controls did
not change. This is owner-scaffolded computation, not an independently authored
whole function. Different task/context means no causal comparison with shipment.

## Next useful step (not authorized)
Review a minimal exact-candidate binding to the existing restricted Docker worker
and host-side grader. Keep all twelve vectors and acceptance criteria fixed,
include input preservation and paired dictionary/list freshness, and fail closed
on hash/scope/verification mismatch. No general executor or broader Python subset
is needed. Any policy/registry binding requires review; candidate execution needs
separate explicit approval after its exact job/call scope is frozen and tested
offline. Do not run this candidate on Windows or apply it to the pilot meanwhile.

Post-generation readiness passed; **62/62 focused trusted-mock/review/inventory
regressions passed**. Full suite not run. These are evaluator checks, not candidate
functional tests. Final staging remained empty and pilot source clean.


## Delivery completed

Following separate execution and application approvals, the unchanged preserved
candidate passed12/12 paired vectors/24calls inside Docker and was subsequently
applied only to allocator.py. See VALIDATION_REVIEW.md for runtime evidence and
historical inventory gap/current read-only confirmation, and APPLICATION_REVIEW.md
for exact-byte delivery/rollback/metadata evidence. Application authorization
expired; the pilot intentionally retains M allocator.py with unchanged Git history.
Do not rerun the frozen generation plan against its stale original-source snapshot
or reset accepted work. No automatic application or standing execution was enabled.
