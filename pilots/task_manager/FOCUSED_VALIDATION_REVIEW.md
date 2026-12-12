# Proposed focused-candidate validation binding — offline approval required

The two-request comparison produced one statically complete Qwen3 implementation.
See the focused pending-list results (local archive).
No functional correctness has been measured.
This document requests no immediate execution and changes no policy or source.

## Exact candidate and fixed acceptance

| Source | SHA256 | Origin |
|---|---|---|
| main.py | f2478a5f77f6d505c1f2d6e25c298fbdf6d0266a5370b31a69b23402da4e654e | Fresh function-focused model response; preserved snapshot |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 | Existing unchanged, reviewed storage implementation |

The exact main snapshot is retained in
`evaluations/runs/focused_pending_candidate_snapshots/focused_main.py.txt`.
Storage bytes are retained in the complete generation report and source fixture.
Verify both from actual bytes before any job construction; never reconstruct a
candidate from its diff or accept caller-supplied hashes as authority.

The existing `pending_cli_cases.json` remains byte-pinned to
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`:

- mixed_pending: incomplete-only output, ordering, exact title spacing.
- plain_list: existing complete/incomplete output unchanged.
- all_completed, empty_storage, absent_storage: empty pending output, return 0,
  no rewriting or creation of storage.
- malformed_json, invalid_shape: original errors and preserved bytes.
- complete_then_pending: two direct calls, retained persistence and filtering.

Eight jobs/nine direct calls, no new vectors or expected-output changes. Expected
results remain host-only. This checks the fixed behavior, not general correctness,
OS-level command launch, packaging or generated-test quality.

## Offline implementation scope proposed for approval

Add the smallest separate, disabled-by-default binding for **only these two source
hashes** and the same eight fixed cases. Keep the existing hand-authored profile
and its historical identities intact; do not replace its main hash, patch globals
at runtime, accept arbitrary descriptors or enable persistent execution.

Reuse the reviewed CLI worker scaffold, storage audit, independent host grading
and Docker transport. Require a unique profile identity and bind every job to exact
source bytes, fixed input-only cases, worker/program hashes and the approved image.
Keep expected outputs outside the worker. No broader filesystem, import, network,
process or resource permissions. No new general execution framework is needed.
Preserve the existing non-root/read-only/network-none/capability/seccomp restrictions,
CPU/memory/PID/time/output limits and disposable-container cleanup.

Use mocks and trusted fixtures only. Focus tests on accepted exact inputs and
rejection of changed/missing/extra source, altered cases, worker drift, forged
results, unknown jobs and unsafe execution attempts. Test independent grading
through the existing strict result/audit rules; never treat mock passing as
functional or native-security evidence. No candidate execution, real probes,
live generation, source application or security-setting change during this step.

## Later execution boundary

After offline implementation is reviewed and tested, a **separate explicit
approval** is required for the eight Docker-only jobs. Before execution, require
fresh resource readiness, exact hashes and image, all eleven mandatory isolation
probes and runtime verification. Stop on missing evidence or failure, no retry,
expire authority on exit and verify cleanup. Exclude the malformed legacy candidate.

No such binding or execution authorization exists yet. The generation approval
has expired and cannot be reused. The next decision is whether to approve the
offline-only binding implementation described above.
