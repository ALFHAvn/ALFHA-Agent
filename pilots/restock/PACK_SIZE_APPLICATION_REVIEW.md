# Restock pack-size delivery review

The preserved Qwen3 candidate defaults an omitted `pack_size` to one, rounds a
positive stock deficit up to a whole pack with integer arithmetic, and uses the
rounded quantity in the existing unit and cost totals. The [single-file diff](../../evaluations/runs/restock_pack_size_application/restock.diff)
changes only the shortage calculation in `plan_restock`.

The exact candidate passed all 14 fixed Docker cases, including six pack-size
cases, following 11 fresh isolation probes. The grader also confirmed input
preservation and fresh results. The 101 focused regressions were run after that
evaluation. These results cover the reviewed function and fixed cases.
See the [functional result](PACK_SIZE_REVIEW.md#pack-size-candidate-functional-result).

## Verified delivery scope

- Destination is `[local path redacted]`.
- The pilot is clean on `codex/restock-delivered` at `a398be95f34147c5fe558345c3e7f1b17dbdb10b`.
- The current file, Git HEAD blob, and rollback copy share SHA-256 `1483d8ba01d8bb8fe1a390789deea510379148b314ed12064f11c220e8ea5112`.
- The reviewed copy and executed candidate share SHA-256 `4100943f3bf1c28c02b185a472eb69e27cfaee0eee7ce7e579dfd9d0c4373cf8`.
- The [preparation packet](../../evaluations/runs/restock_pack_size_application/preparation.json)
  has SHA-256 `32622dbc979b7605d0b834a7aad71f17c645bf5dc8849611133013959e11f405`.
  It records source and protected-pilot snapshots, the exact diff, Windows
  owner, ACL and attributes, and the pinned replacement helper. The reviewed
  copy and rollback backup are outside the pilot repository.

Path checks found regular, single-link files and ordinary pilot ancestors.
The pilot and all seven protected source snapshots matched the functional
execution packet. Temporary Git staging was empty. Preparation only read or
copied bytes and inspected Git and filesystem metadata.

## Procedure for one separately approved application

1. Recheck the packet, result and helper hashes, exact destination, pilot branch,
   HEAD, index, snapshots, paths, hardlinks, Windows permissions and active
   workload state. Stop on missing evidence or a conflict.
2. Claim the one approved attempt. Create a fresh exact-byte rollback copy
   outside the pilot and one owned replacement sibling beside the destination.
   Verify both hashes and require the sibling's Windows metadata to match the
   destination. Recheck the destination immediately before replacement.
3. Use the already reviewed Windows helper with the explicit nonempty absolute
   rollback path and its original-byte hash. Confirm the resulting SHA-256,
   owner, ACL and attributes. Require `restock.py` to be the sole worktree
   modification and verify the remaining pilot files, Git state and protected
   sources against the packet.
4. If verification fails, restore from the rollback copy only if restoration
   is necessary and the observed destination state makes it safe. Stop for
   review if concurrent bytes are ambiguous. Preserve the outcome, remove
   verified owned temporary siblings and expire the application authority.

The proposed scope covers one replacement and conditional rollback for this
file only. Git checkpointing, generation, candidate execution and retries are
outside this approval. A successful delivery leaves an unstaged `restock.py`
change for review. Rechecks can detect observed conflicts and cannot guarantee
exclusion of an external writer.

## Approved application completed on 2026-11-23

The replacement ran once. The final `restock.py` SHA-256 matches the tested
candidate above. Windows owner, ACL and attributes matched the reviewed
metadata. The other pilot file, Git state and seven protected projects matched
their snapshots. The pilot remains on `codex/restock-delivered` at the same HEAD
with only `restock.py` modified in the worktree.

Rollback was unnecessary. The fresh original-byte backup and the
[application result](../../evaluations/runs/restock_pack_size_application/delivery-approved/result.json)
are retained outside the pilot. The result SHA-256 is
`a3d3854802c6a2f391d0e4cf236090d597a60c668472a0b8a14063866836e42f`.
Temporary delivery files and Git staging were absent at closure. The one-use
authorization expired. Test evidence remains the 14 functional cases, 11
isolation probes and 101 focused regressions from the evaluation.
