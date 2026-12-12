# Replenishment implementation: actual functional results

Completed 2026-11-04 after separate execution approval. Exactly ONE Docker job ran
EIGHT fixed calls for the unchanged Qwen3-generated candidate. No retries or source
application. This validates this implementation on these inputs; it does not
establish general coding reliability or that any prompt change caused the success.

Candidate restock.py SHA256:
`1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112`.
Execution packet SHA256:
`769da27b889695f103b4f024d31940bb7042456c5c539926c2eea6790cda8b79`.
Full result: `evaluations/runs/restock_functional_result.json`, SHA256
`ddea53450ed6c3c961546d2503d401df547834c3df472906caaa633386f72659`.

## Independent grading

| Fixed call | Functional result | Inputs unchanged | Fresh output containers |
| --- | --- | --- | --- |
| empty | Passed | Passed | Passed |
| sufficient | Passed | Passed | Passed |
| exact | Passed | Passed | Passed |
| one | Passed | Passed | Passed |
| mixed | Passed | Passed | Passed |
| duplicate_sku | Passed | Passed | Passed |
| zero_cost | Passed | Passed | Passed |
| zero_target | Passed | Passed | Passed |

**8/8 vectors passed; zero unexecuted.** Exact return dictionaries, ordered records,
string values and integer types matched independently frozen expectations. Trusted
worker observations found distinct result/list/record identities, including no
aliases to original nested input containers. All nested input arguments matched
their before-call values. No runtime exceptions, malformed frames, policy rejections
or implementation failures were recorded. The same candidate passed static review
and functional validation; no code or expected values were repaired between them.

## Actual isolation and closure evidence

Before candidate execution, all11 fresh mandatory probes passed with behavioral
evidence: normal calculation, wall timeout, network denial, host-file denial,
memory limit, CPU limit, process limit, read-only/non-root execution, output limit,
unsafe-configuration rejection and cleanup. Required runtime verification before,
during and after the job passed, including strict raw transport and cleanup checks.
The default restricted Python policy accepted the exact candidate; only the approved
exact-hash observation binding was used. Existing pinned image, network/filesystem/
identity/CPU/RAM/PID/output/time controls were unchanged. No recorded security anomaly.
This is evidence for the exercised controls, not proof of perfect isolation.

Docker host resource checks used the existing2GiB RAM/4GiB commit requirements
(shared regression readiness profile), not the model-generation thresholds. Native
Docker transport owned its workload lock; no nested lock acquisition. One-use
consumption marker prevents relaunch; no new model request was sent.

Authorization expired on completion. Profile EXECUTION_ENABLED remains False,
profile.execute and backend.execute remain blocked by default. Initial, post-probe,
final and fresh post-regression inventory checks passed; no ALFHA execution containers
remain. Temporary Git staging is empty. Original replenishment stub and all six
protected project snapshots remain unchanged. No candidate ran on Windows.
Complete raw probe/runtime/inspection/stdout/grading evidence is retained in the
result file, not just the summary above. `restock_functional_closure.json` and
`restock_post_regression_inventory.json` preserve final verification.

**86/86 focused post-execution regressions passed**, with zero failures/errors/skips,
under resource readiness and workload exclusion. No full-suite rerun is claimed.
Logs: `evaluations/runs/restock_post_execution_regressions.log`.

## Practical next step

Qwen3 independently generated the computational implementation from trusted
requirements/signature/docstring/stub. The workflow and approval/grading were
supervised. This is a functionally validated implementation, not yet a delivered
source change. Preserve source/response/acceptance hashes and test evidence.
Prepare a minimal reversible restock.py-only delivery procedure with exact-byte
backup, file/link/ACL checks and conflict detection. Source application requires
separate explicit approval; no Git checkpoint or further execution is implied.
Do not repeat generation or expand evaluation infrastructure for this passing task.

## Delivered after separate approval

2026-11-04: only the tested restock.py bytes were applied to the disposable source.
Hash/ACL/attributes and all other files/projects/Git history verified; no restoration
needed. Source intentionally M restock.py on unchanged main HEAD; root audit docs
committed separately. No additional code/tests/Docker/model execution during delivery.
See [application evidence](APPLICATION_REVIEW.md). Prior8/8 vectors and86/86 focused
checks remain the actual results. This is one supervised Qwen-generated feature
implementation and delivery, not general coding reliability. Authority expired.
