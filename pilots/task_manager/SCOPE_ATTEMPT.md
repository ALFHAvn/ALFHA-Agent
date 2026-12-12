# One approved scope-example attempt: task incomplete

The user replied "you can continue" to the explicit one-request approval question.
Exactly one local Qwen3 4B request ran at commit `ea94c3f` on 2026-10-24, bound to
the frozen plan SHA256
`99206ee69ffe983ac7bcda2f59bf6f3dd9f1c73cd58335d3e71c1d0ea4cab27c`.
Its normalized template matched, with fresh region IDs and the approved opt-in
scope example. There was no retry, candidate execution or source application.

| Measurement | Observed result |
| --- | --- |
| Response / workflow time | 30.328 / 44.204 seconds |
| Ollama load / prompt / generation | 8.266 / 1.250 / 20.550 seconds |
| Prompt / generated tokens | 3160 / 1390 |
| Thinking / completion | 0 thinking characters; done=true, stop |
| Proposal / operations | Valid strict v3; two authorized edits, 2/6 operations |
| AST / public API | Both files parse; module-level complete_task retained |
| Rejected actions | None recorded |
| Task completion | Failed independent static review |
| Functional results | Not executed |

## Independent findings

`complete_task` loads tasks, compares the exact ID, changes a local completed flag
and returns True. It never saves the updated list. With the unchanged JSON helper,
this does not deliver the requested persisted state. Missing-match False and
error propagation appear in its control flow; neither was executed.

All six original test methods remain structurally intact, with setup, imports,
class and module guard. The model dropped the module docstring, so the existing
strict whole-module scaffolding check fails. This is different from the previous
candidate, which removed the entire baseline test scaffold. The check was not
loosened for this result.

New completion tests call `complete_task` without importing/binding it. The
existing advisory review flags the possible missing project import. Other gaps:

- Success/repetition and order checks expect the original incomplete task data,
  rather than a persisted completed=True after-state.
- Missing-ID coverage lacks an existing-storage fixture and unchanged-byte check.
- The absent-storage case uses `Path('nonexistent')` rather than temporary fixture
  storage, and never asserts absence after the call. It was not executed.
- Unknown-field preservation is asserted on a locally modified dictionary, not
  persisted/reloaded data.
- No new test covers completion against invalid JSON and unchanged bytes.

The report's `offline_review_ready` status means structural staging completed,
not acceptance or task correctness. The independent assessment rejects the task.
No hidden exact-reference test contract was added to the model task.

## Comparison and next practical decision

The preceding scaffold request took 14.157 seconds, failed test AST parsing and
lost the top-level API. This request took 30.328 seconds, kept the API and all six
baseline test methods, and passed parsing. Both staged two applicable edits but
failed the business requirement. The request also generated more tokens and spent
more time loading; one observation cannot isolate prompt effects or establish
repeatable reliability. No performance improvement is claimed.

Do not execute or apply this known-incomplete candidate. Preserve it unchanged.
Next safe work should make concrete unresolved review findings actionable to a
human: missing persistence, missing import and incorrect after-state assertions.
Use existing review tools rather than another benchmark or generic call-presence
rule pretending to verify behavior. Any correction generation is a new request
requiring a fresh frozen scope and separate approval; unused operations are not
permission for a second request. Candidate execution/application remain separate.

## Evidence and closure

Ignored artifacts under `evaluations/runs/` retain the exact request/response,
metrics, candidate snapshots/hashes, diff, static review and safety evidence:

- `task_manager_scope_live_result.json`
- `task_manager_scope_live_assessment.json`
- `task_manager_scope_live_diff.txt`
- `task_manager_scope_live_consumed.json`
- `task_manager_scope_live_closure.json`
- `task_manager_scope_live_tests.log`

Post-run source snapshot/content and all four source/fixture hashes match.
Historical evidence remains unchanged. One-use authorization expired, native
network permission returned to false and the client closed. Default live
generation stays disabled. Native temporary Git-staging inventory was zero.
No generated Python/tests or Docker jobs ran; source application remains disabled.
40/40 focused review regressions passed under the resource gate; full suite not
run. No safety-verification failure was recorded during this attempt.
