# Search correction using the actual failed context

The subsequently approved invocation stopped before generation because the external
verifier ran in a different temporary-directory context. Zero requests/edits; no
retry. Authorization expired. See SEARCH_FAILED_CONTEXT_ABORT.md. The frozen
preparation below is retained unchanged; it is not a renewed authorization.
The new single-process launch proposal is in SEARCH_SINGLE_PROCESS_REVIEW.md;
it supersedes manual verifier/CLI coordination and still requires fresh approval.

Preparation only. No model request, candidate execution or source application has
been authorized or performed. This is a proposed feedback-assisted correction,
not independent first-attempt completion and not another hand-repaired candidate.

## What changes and why

The previous correction asked for a complete function against the original unsolved
baseline, which did not contain the failed global --search registration. It repeated
the same mistake despite explicit feedback. The model's reason remains unknown.

This request instead presents the exact second failed candidate as current input.
The existing AST advisory supplies root parser line 11, list_parser line 15 and
conditional correction guidance. The request explicitly selects list-only scope
and asks for the smallest necessary change in the complete main function while
preserving every original requirement. No corrected source or solution is supplied.

A new owned disposable repository contains only the exact failed main.py and
unchanged storage.py. No existing pilot or dirty source state was changed:
workspace/task-manager-search-feedback-context, commit
46ba6d85ee6e062d359e46621988791c92d79f7d. Copying preserved bytes into this context
does not execute them or apply them to an original project. Keep the context clean
for a future preview; saved line numbers are not a permission expansion.

| Context file | SHA256 | Permission |
| --- | --- | --- |
| main.py | 1def29298adeffa8c62d6be40f1b11941e950313df26d0ce2994a630894678e4 | read/modify whole main, lines 8-41, staging only |
| storage.py | 0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02 | read only |

## Frozen request for separate approval

- Task: pilots/task_manager/search_failed_context_task.json.
- Plan: evaluations/task_manager_search_failed_context_plan.json.
- Plan SHA256: 1ad0cee86f1b71d64114c5d9d00c6a2da61b665a27e924cb8632be783d917dd1.
- Exactly one qwen2.5-coder:3b-instruct-q4_K_M generation request; no retry,
  fallback or corrective follow-up. Same model as both failed search attempts;
  Qwen3 remains ALFHA's default.
- Expected installed digest:
  f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225.
- Existing coding_review one-use API, function-focused-v1, bounded-direct:
  think=false, temperature 0, context 8192, output cap 4096, HTTP timeout 180 s,
  six-operation ceiling and strict atomic region validation. Normalized request
  data is 12,992 UTF-8 bytes; no token count is inferred from that byte length.
- Fresh 4 GiB available RAM / 10 GiB commit generation gate, exact model/source/
  request identity, current confirmation and completion checks are mandatory.
  Offline readiness does not establish generation readiness or current model
  residency. Stop on mandatory failure; do not retry or lower thresholds.
- No generated tests, candidate execution, Docker jobs or source application.
  Only isolated main.py edits; storage and code outside the selected function
  remain unchanged. No new files, imports, dependencies or permissions.

Acceptance remains the original search requirements and fixed search/pending
manifest, SHA256 3e8648cca08f5a382f217839f64a0a4834ee528a96201934c8d34eb953c0a7b1.
Check root registration absent, list registration retained, full signature and all
branches preserved, case-insensitive title filtering, literal query spaces, AND
with pending, exact output and no listing writes. Static acceptance cannot prove
behavior; any later execution requires a separately reviewed exact candidate.

## Offline verification and remaining uncertainty

55/55 focused tests passed, including three new frozen-context checks and existing
search-plan, Python review and regression-inventory tests. A real offline preview
was prepared through the existing guarded API and cancelled; zero model requests,
original sources unchanged, no temporary Git staging remains. Exact snapshots and
historical reports were not rewritten. Evidence is retained under evaluations/runs/
in search_failed_context_preparation.json and search_failed_context_tests.*.

If approved later, preserve the full response, diff, applicability, budget, static
criteria, candidate hashes and timing, then verify expiration and cleanup. Distinguish
model correction from valid edits alone. Source context and feedback presentation
both differ from the earlier trial, so one result cannot isolate causality or
establish repeatable correction ability. Do not repeat the attempt silently.
