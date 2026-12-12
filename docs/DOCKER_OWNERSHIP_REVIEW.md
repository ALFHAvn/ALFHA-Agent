# Docker evaluator ownership review

The pack-size run stopped on a verified Docker inventory containing the exited
ModelHub app and database. The readiness gate matched `alfha` anywhere in a
name or label. The evaluator transport creates standalone containers named
`alfha-eval-` followed by 32 lowercase hexadecimal digits, with the label
`alfha.execution=security-probe`. The same transport currently uses the name
for forced removal and timeout termination, even when create returned an error.
That cleanup path needs to change alongside the readiness rule.

## Proposed readiness rule

| Inventory evidence | Result |
| --- | --- |
| Ordinary name and no reserved ownership claim, including the two ModelHub Compose rows | Unrelated. Keep the row in the full inventory. |
| Exact reserved evaluator name and exactly one matching evaluator label | Evaluator markers match. Block readiness with `cleanup_required`. |
| Reserved name or label claim with missing, malformed, duplicated, or conflicting metadata | Block with `ownership_conflict` and report separately in `ambiguous_evaluator_containers`. |
| Incomplete, malformed, or unavailable inventory | Preserve the existing fail-closed inventory behavior. |

A Compose project claim conflicts with evaluator markers. Docker inventory
flattens labels into a string, so unclear mentions of the reserved ownership
key are treated as ambiguous. Inventory classification provides readiness
evidence only. It grants no cleanup authority.

## Proposed destructive-operation guard

The transport records the full 64-digit container ID only after its own bounded
create command succeeds. Before start, kill, or removal, inspection by that
exact ID must match the record, reserved name, and structured ownership label.
The operation itself targets the recorded ID. Failed or malformed creation,
missing records, and conflicting inspection metadata block destructive commands.
If cleanup cannot be verified, the transport remains poisoned. The record is
local to the current execution and is cleared on exit. Historical reports and
inventory rows cannot restore it.

The draft keeps the pinned image, engine context, command bounds, resource
limits, and all mandatory isolation checks. It updates only the three existing
exact profiles' dependency pins affected by the transport revision. Historical
packets remain byte-for-byte evidence of their original revisions and would
fail binding checks after activation. A new pack-size execution packet must be
prepared for the same candidate and 14 cases after the approved change.

## Offline verification and approval scope

The draft is [proposed.patch](../evaluations/runs/docker_ownership_review/proposed.patch).
SHA-256 `dabb9b42fb47a7a3a07110ec10bab5ecfa9eb72a4629e11e24ea3724bec964e2`.
`git apply --check` passed. The patch covers readiness, transport identity checks,
their deterministic mocks, and the three dependent profile pin updates.

111 focused tests passed in a scratch copy using the proposed file bytes.
The mocks cover both projects' names, missing or duplicated labels, Compose
conflicts, unknown inventories, mismatched IDs, failed creation, and identity
changes at timeout. They verify that successful kill and removal use the exact
created ID and that conflicting paths issue neither command. The worker and
profile tests used static or synthetic inputs. Full log and reproducible check
script are under `evaluations/runs/docker_ownership_review/`.

Production files have not been patched. No Docker command, candidate execution,
or ModelHub operation was performed during this review. Approving this draft
would authorize applying the reviewed offline policy and test changes only.
Executing the pack-size candidate would still require a separate approval for
one frozen Docker job with 14 calls after all 11 fresh mandatory probes pass.

## Applied on 2026-11-12

The approved patch is applied. Git initially converted six reviewed files to
CRLF and the first regression run reported 24 dependency hash errors. Restoring
the exact tested bytes resolved the errors. All 111 focused checks then passed
in the Agent checkout.

A bounded read-only Docker inventory found both ModelHub containers and returned
`ready` with zero evaluator rows and zero ownership conflicts. The raw result
is in `evaluations/runs/docker_ownership_applied_inventory.json`.

The refreshed packet is
`evaluations/runs/restock_pack_size_execution_review_owned_ids.json` with SHA-256
`fb26d7ef6ef0ee9433dbedfa66ff41b149d802258b10e8c44a538c3ac35c146e`.
It binds the same candidate, 14 cases, and worker program to the reviewed
transport revision. The fresh isolation probes and candidate job require the
separate execution approval.
