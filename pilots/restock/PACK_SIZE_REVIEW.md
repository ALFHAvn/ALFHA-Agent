# Supplier pack sizes

The delivered replenishment planner currently orders the exact stock deficit.
Supplier pack sizes require rounding that deficit up to the smallest purchasable
multiple. A missing `pack_size` means one unit per pack. The existing planner
will use the rounded quantity for the purchase list, unit total, and cost.

The source is `[local path redacted]` at
`a398be95f34147c5fe558345c3e7f1b17dbdb10b`. Only the existing shortage assignment
at `restock.py` line 7 is editable in isolated staging. The selected statements
must stay inside the loop. The surrounding function, signature, output dictionary,
and README are preserved by scope. This is a maintenance task on the tested
implementation with a smaller ownership boundary than the summary experiment.

The [fixed cases](pack_size_acceptance.json) carry forward all eight original
vectors and add six for pack rounding, exact multiples, sufficient stock,
zero-cost purchases, duplicate SKU ordering, and integer precision above 2^53.
They also require unchanged inputs and fresh output containers. Independent
fixture arithmetic verified the expected values. The normal CLI preview verified
the source and protected snapshots, then closed with empty staging. The evidence
is retained in `evaluations/runs/restock_pack_size_preview.log`. All 22 focused
offline checks passed, including statement scope and malformed-edit rejection.

The frozen plan (local archive) has SHA-256
`4f0bb9f482527cd73e90d1e4851161b636023538f27b35112f7e9232e82e135a`.
The scope is one Qwen3 4B generation request and one editable region, with the
existing six-operation ceiling, model identity check, readiness gates, and
180-second timeout. The approval expires after the attempt. Functional grading
and source application would each need a separate review and authorization.

After approval, use the normal one-use confirmation route.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/restock/pack_size_task.json --plan evaluations/restock_pack_size_plan.json --plan-sha256 '4f0bb9f482527cd73e90d1e4851161b636023538f27b35112f7e9232e82e135a' --generate --model-digest '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
```

Review the exact diff, parsing, compilation, and preservation of surrounding
source. Check the arithmetic and default behavior before considering a separate
Docker execution review for the 14 vectors.

## Approved generation result

One Qwen3 response returned in 10.453 seconds and staged one replacement at
the authorized assignment. Parsing, compilation, and preservation of the
surrounding source passed. The proposal fails the implementation contract:

- It reads `item['pack_size']` before testing for `None`. A record with the
  field absent would raise `KeyError` instead of using the default of one.
- The second assignment overwrites the first. It rounds the deficit and
  then subtracts stock again. For stock 5, target 8, and pack size 4, the
  expression gives `max(0, 4 - 5)` instead of purchasing four units.

These are static findings. All 14 functional cases remain unexecuted. No
execution binding is warranted for this candidate. The source and seven
protected snapshots matched, staging was empty, and authorization expired.
All 77 focused offline checks passed.

The preserved report and candidate are under `evaluations/runs/restock_pack_size_*`.
Native report SHA-256
`87cd9a9b872026f16a219fedf5bb4f4f7de2c322f7681c2b06060c1df27dedb2`.
Candidate `restock.py` SHA-256
`e74bffe552e80e11422e570adc7459fbeb0cf3898d5449c0e9ce1e95950f48b6`.

## Prepared comparison with worked examples

The new task (local archive) adds two examples to the original
description. Stock 2 and target 9 with a pack size of 4 require 8 units. Stock 4
and target 9 with the key absent require 5 units. The text asks the model to
account for stock once and distinguish an absent key from a present value. The
examples use inputs distinct from the 14 fixed acceptance cases.

The new frozen plan (local archive)
has SHA-256 `4715f394e1e53fdf1548d074fd184b2952388e4ca2ae8094fd4bda253a4fabe3`.
The normalized template comparison verified that only the task description
changed. The editable assignment, model settings, source snapshots, acceptance
hash, six-operation ceiling, and 180-second timeout match the first attempt.
The normal CLI preview passed, with empty staging and zero model requests.
Evidence is saved in `evaluations/runs/restock_pack_size_examples_preview.log`.

The proposed scope is one fresh Qwen3 generation request with no retries.
Assess the absent-field path and the rounded result when existing stock is
positive before considering a separate Docker validation request. A single
comparison will give one observation under the revised prompt.

```powershell
.venv\Scripts\python.exe -B -m coding_review pilots/restock/pack_size_examples_task.json --plan evaluations/restock_pack_size_examples_plan.json --plan-sha256 '4715f394e1e53fdf1548d074fd184b2952388e4ca2ae8094fd4bda253a4fabe3' --generate --model-digest '359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7'
```

## Worked-example result and proposed offline binding

The approved request returned in 8.672 seconds and staged one replacement for
the original assignment. The candidate uses `item.get('pack_size', 1)`, computes
the deficit once, and rounds it with integer division. Static inspection found
the expected zero-deficit and exact-multiple behavior. The surrounding source and
README matched their original bytes. Parsing, compilation, and the existing
restricted Python policy passed. Both defects observed in the first response are
absent from this candidate. This is one comparison between two requests.

Candidate `restock.py` SHA-256
`4100943f3bf1c28c02b185a472eb69e27cfaee0eee7ce7e579dfd9d0c4373cf8`.
Acceptance manifest SHA-256
`28a4044cfa1dbcea6d6d185d9444bc684a99b666f89c2a711640947a7ae71239`.
Native report SHA-256
`6c11b4241128676eab9c235a68fd2ea0eaa84ad4fdab7c501d928a605cd33893`.
Evidence is retained under `evaluations/runs/restock_pack_size_examples_*`.
All 77 focused offline checks passed. The source and seven protected snapshots
matched, staging was discarded, and the one-use authorization expired.
All 14 candidate calls remain unexecuted.

The proposed next scope is offline implementation and mocked testing of a
separate, disabled exact-hash validation profile for these candidate and manifest
bytes. Reuse the existing pure-function worker, restock freshness observer,
strict host grader, and pinned Docker transport. Preserve the original delivered
profile and its eight-case binding. Mocked checks will cover wrong hashes, scope,
policy, typed results, input preservation, and missing freshness evidence.

A later execution review would specify one Docker job with 14 calls after all
11 fresh isolation probes. It would require separate approval. The proposed
offline scope grants no candidate execution or source application.

## Offline binding ready for execution review

The separate `evaluations/restock_pack_size_profile.py` binds the candidate and
14-case manifest above. It reuses the delivered profile's observation step and
the existing worker and host grader. The original profile and eight-case
binding retain their pinned identities. The pack-size profile is disabled and
its `execute()` entry point returns `blocked`. Expected values remain on the
host. Freshness is observed by trusted code outside the candidate namespace.

All 91 focused offline checks passed. The generated program compiled as text,
and two separate Python hash seeds reproduced its program hash. Tests used
synthetic results to verify exact types, nested input preservation, freshness,
cleanup evidence, and rejection of mismatched identities and authorization.
Source snapshots matched and temporary staging was empty.

The frozen packet is `evaluations/runs/restock_pack_size_execution_review.json`.
Packet SHA-256 `bc96d4dc8176dc683040053d8e57294b169afb183e9b040c96fe542a6e02d622`.
Profile SHA-256 `e6f8062b53809cba4186a007be2f409f64a6bf5ec39c4e3c3416a5699cf1ccad`.
Program SHA-256 `a841eb2b56a0097d8c24b7a3ff185720aec2a702cac548656518b1b7b3487fa4`.

The proposed execution scope is one Docker job with exactly the 14 fixed calls,
after all 11 fresh mandatory isolation probes. The pinned image, resource limits,
2 GiB RAM and 4 GiB commit-headroom gates, and runtime verification apply. A
mandatory failure stops the attempt. Final inventory must verify empty. All
functional cases are still unexecuted. This scope requires separate approval.

## Approved execution stopped at inventory preflight

On 2026-11-11 the definitive inventory returned two exited containers from the
separate `alfha-modelhub` Compose project, `alfha-modelhub-app-1` and
`alfha-modelhub-db-1`. The readiness gate classified both as owned because it
searches for `alfha` anywhere in a container name or label string. The initial
and final inventories were both verified and both reported `cleanup_required`.
The first wake-up poll timed out, then the service responded and supplied a
complete inventory. The ownership match was the blocker.

The runner stopped before the isolation probes. It attempted zero jobs and
dispatched zero workers, leaving all 14 functional cases unexecuted. The ModelHub
containers were left untouched. Authorization expired, default execution remains
disabled, source snapshots matched, and staging was empty. All 20 focused
readiness and profile checks passed.

Full initial and final inventory evidence is preserved in
`evaluations/runs/restock_pack_size_functional_result.json` with SHA-256
`55e6ec9dd1697a3a4ff436be39179918f5000297d344ce4dfee9231145c7d30e`.
The next offline review should compare the inventory rule against the reserved
`alfha-eval-` names and `alfha.execution` label used by the transport. A change
to the readiness gate requires separate review and approval. Any later
candidate attempt also requires fresh execution approval.

## Refreshed execution attempt on 2026-11-12

The refreshed packet and source snapshot checks passed. Host readiness stopped
the attempt at 1.79 GiB available RAM against the required 2 GiB. Commit
headroom was 15.77 GiB against the required 4 GiB. Zero isolation probes and
zero candidate calls ran. Authorization expired and default execution stayed
disabled. The source snapshots matched and staging was empty.

The final read-only inventory verified readiness with both ModelHub containers
present, zero evaluator containers, and zero ownership conflicts. The full
result is `evaluations/runs/restock_pack_size_owned_ids_result.json`, SHA-256
`6176f63c041b8069c65c96a06f16483923cc33b9ccef3f33b9b0e4a4b9df44be`.
The 14 functional cases remain pending. A new attempt requires sufficient
host resources and separate execution approval.

## Pack-size candidate functional result

On 2026-11-12, all 11 fresh Docker isolation probes passed before one worker
job ran. The preserved Qwen3 candidate passed all 14 fixed cases, including
all six pack-rounding cases. The grader confirmed unchanged arguments and
fresh results for every call. There were no runtime or policy failures.

Authorization expired, default execution remained disabled, source snapshots
matched, and staging was empty. Final inventory found no evaluator containers
or ownership conflicts. Both unrelated ModelHub containers remained running.
All 101 focused regressions passed.

Complete evidence is in `evaluations/runs/restock_pack_size_owned_ids_retry_result.json`
with SHA-256 `a77578b7e3f02d35e946132fe375184c66b05eb496f66610f52ade249e5dbc62`.
The candidate remains review-only. Delivery requires a separate exact-byte
review and approval.
