# Search correction result and assisted delivery draft

The proposed offline binding was subsequently approved and tested. Current
implementation status and the separately pending execution scope are recorded
in SEARCH_BINDING_STATUS.md. No candidate execution is implied by that update.

The separately approved correction at 7282272 completed with one model request.
It failed the same static contract. No third model request, candidate execution
or source application followed. A separate Codex-authored draft now removes only
the offending line for review; it is not an independent local-model success.

## Actual model outcome

| Observation | Correction |
| --- | --- |
| Response | 10.406 seconds |
| Loading / prompt / generation | 4.612 / 0.623 / 5.001 seconds |
| Prompt / generated tokens | 2,277 / 518 |
| Completion | done=true, stop, no thinking content |
| Edit | One valid main.py region edit, 1/6 operations, no rejected actions |
| Syntax | AST and independent compilation without execution passed |
| Task acceptance | Failed: global --search repeated despite explicit feedback |
| Functional tests | Not executed |

The second candidate still registers --search on parser and list_parser. The
saved advisory identified the duplicate. Compared with the first generated
candidate it simplified query initialization but did not correct the requested
scope. Why the model ignored the restriction is unknown; no thinking trace exists.
Lower reported loading time accompanies the faster response, not a demonstrated
coding-quality improvement. Budget, transport and edit matching were not blockers.

There are two real search-generation responses, both static contract failures.
The earlier confirmation rejection sent zero requests and is a separate operator
failure. No failed response was silently retried or relabeled as success.

Exact second candidate main.py:
`1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4`.
Original native report: evaluations/runs/search_correction_live_result.json,
SHA256 `4655b31adcb24fb5680ee2f20198ed99fb8040436a787642b6d106dcce33551a`.
Separate retained source/diff/assessment: search_correction_main.py.txt,
search_correction_diff.txt and search_correction_assessment.json in the same directory.

## Explicit reviewed repair, not automatic candidate modification

Rather than another prompt variant, Codex prepared a separate draft by deleting
exactly this single root-parser statement from the second candidate:

```python
    parser.add_argument('--search', type=str, default='')
```

The list_parser registration, search filter, other code and storage bytes remain
unchanged. Both original model snapshots/reports remain intact. This deletion is
a transparent offline developer edit, not an ALFHA automatic repair rule. Duplicate
flags can be intentional in other applications; never remove them generically.

| Assisted draft source | SHA256 |
| --- | --- |
| main.py | ec8f4eadbb8b00605b692db384010c8cefb339e89bedf5643a791f924d3770de |
| storage.py, unchanged | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 |

The exact draft was staged using the existing offline Git review API against the
unchanged clean baseline, then discarded. Saved staged bytes matched the draft;
the duplicate-option advisory is absent. Static review finds only list-local
search, lowercased substring matching, literal query whitespace, empty-query all
match, pending composition, unchanged print/add/complete/error code and preserved
outside-region/storage bytes. Compilation without execution passed. None of these
findings establishes actual parser, persistence or output behavior.

Inspectable evidence under evaluations/runs/:

- search_assisted_main.py.txt and search_assisted_storage.py.txt: exact draft.
- search_assisted_repair_diff.txt: the one-line difference from the model output.
- search_assisted_combined_diff.txt and search_assisted_staging_review.json:
  full isolated diff/review against the baseline, not an applied source change.
- search_assisted_validation_review.json: full source/provenance and fixed scope,
  SHA256 `c37fbf617f86c64b25799c32ca052460fdfa43aa8aaa2f7f464bb4a0c26f1e91`.

## Actual checks and closure

**58/58 focused trusted regressions passed** under resource readiness after the
correction/draft work. This is not a full-suite result and no candidate tests ran.
Evidence: search_correction_post_tests.log, search_correction_post_status.json and
search_correction_post_readiness.json. Offline staging is separate developer work;
it is not an additional model operation or an extension of its six-call ceiling.

Generation authorization expired, all five original projects plus the clean search
baseline match, temporary staging is empty, default model/settings remain unchanged.
No Docker job/probe or runtime policy change occurred. The existing CLI profile
explicitly rejects this new main hash and default execute remains blocked; proof
is retained as search_assisted_default_deny.json. No fresh Docker readiness,
isolation or functional success is claimed.

## Proposed offline validation binding — approval required

To finish this useful feature, request offline-only implementation of a separate,
disabled-by-default binding for **only the two assisted-draft hashes above**.
Keep original hand-authored and model bindings unchanged; no runtime global
patching, generic trusted-hash registry or broad execution API. Reuse the reviewed
CLI worker scaffold, scoped filesystem audit, strict transport/evidence validation
and host-side grading. Main/storage source stay exact and immutable.

Reuse nine search/add acceptance cases from search_acceptance.json, hash
`3e8648cca08f5a382f217839f64a0a4834ee528a96201934c8d34eb953c0a7b1`,
and eight pending cases/nine calls from pending_cli_cases.json, hash
`f45a84ee1ccf9e1a5a8fa591eef348690bbc7a0b720947235a1b0d63ad78f678`.
Future fixed scope: **17 cases, 18 direct CLI calls**, no changed expected outputs.
Namespace case IDs by search/pending to avoid collisions without editing fixtures.
Only the new preserve-add host oracle needs fixed UUID-format/output-to-storage
consistency checking; expected values/regex and grading stay outside candidate control.
No arbitrary patterns or caller-provided grading code. Both result values and
existing data/order must be checked. Listing cases require unchanged storage bytes
and no creation for absent input. Root-option scope remains a static review finding;
the cases are not exhaustive of all argument permutations.

No broader imports/method policy, filesystem, network, process or resource permissions.
Use only existing per-container scratch and fixed --file injection; never host paths,
mounts, credentials or Docker socket. Preserve pinned image and all non-root,
read-only/network-none, capability/seccomp and CPU/memory/PID/time/output restrictions.
No change to the general pure-function policy merely because CLI source uses imports.

Develop with mocks/trusted fixtures only. Test exact-source acceptance and hash/file/
case drift rejection, wrong UUID/output/state, preserved data/bytes, malformed/forged/
partial results, missing isolation evidence, timeout/output/cleanup failure and denied
native execution. Do not execute the assisted draft or original model candidates,
change source projects, or send new generation requests during implementation.

This new source binding is an execution-policy exception and requires approval
before implementation. After it is tested and exact programs are frozen, obtain
**separate approval** for the 17 Docker jobs/18 calls, fresh Docker 2 GiB RAM/4 GiB
commit readiness, all 11 fresh probes and runtime verification. No retries; stop
on mandatory failure, expire authority and verify cleanup/source preservation.
Any eventual pass credits the model plus explicit Codex repair, not independent
ALFHA completion. Source application needs its own later reviewed approval.
