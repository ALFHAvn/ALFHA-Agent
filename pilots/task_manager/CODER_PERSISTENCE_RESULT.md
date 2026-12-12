# Coder 3B persistence correction result

One separately approved generation-only request used the frozen plan at 6a66b0d.
All mandatory preflight checks passed. The response was complete and accepted
inside isolated staging; no retry, candidate execution or source application ran.

## Actual observations

- Exact model: qwen2.5-coder:3b-instruct-q4_K_M, installed SHA256
  f72c60cabf6237b07f6e632b2c48d533cef25eda2efbd34bed21c5e9c01e6225.
- Response 10.188 seconds; loading 6.732 s, prompt processing 0.661 s,
  generation 2.607 s. Prompt tokens 2,244; generated tokens 253.
- done=true, done_reason=stop; no thinking content, truncation or timeout.
- One accepted storage.py edit, 1/6 operations; zero rejected edits.
- AST parsing and compilation without execution passed. Entire function signature,
  authorized surrounding source and read-only main.py were preserved.
- Candidate storage.py SHA256:
  611d8064916f4e8e04bacfb62870cdd49709ec8c7a176f84a380233409216799.

Independent static inspection confirmed the matched branch has exactly:
set completed=True, save_tasks(path, tasks), return True. The loop uses exact
case-sensitive ID equality. Other fields/tasks/order are not mutated; missing,
empty and absent storage fall through to False without saving. Existing load
validation runs before the try block and its errors propagate. Repeated or already
completed matches still save and return True, as permitted by the fixed criteria.
This is **static task completion**, not verified functional correctness.

Review caveat: the inherited try/except ValueError now encloses saving and could
suppress a ValueError raised by the save helper. This was not exercised. Existing
fixed cases do not establish arbitrary save-failure handling, durability under
interruption, or concurrent-writer safety. Do not silently repair the candidate
or claim these behaviors were tested.

## Comparison and provenance

| Preserved correction attempt | Response | Static result |
| --- | --- | --- |
| Qwen3 bounded-direct | 7.984 s | Valid edit, missing persistence |
| Qwen3 bounded-thinking | 71.953 s | Output cap exhausted, no proposal |
| Coder 3B bounded-direct | 10.188 s | Valid edit, save before success present |

The Coder request kept the same correction description, earlier failed-function
feedback, source baseline, schema, acceptance and settings as the Qwen3 direct
correction; only model identity changed. Actual tokenizer counts and loading
durations differ. This is a feedback-assisted model correction, not an unaided
first solution or a hand-authored solution credited to the model. One sample
supports further functional review, not a default-model change or reliability claim.

## Evidence, tests and boundaries

Ignored local evidence remains preserved:

- evaluations/runs/persistence_coder_live_results.json: exact request/response,
  candidate files, hashes, combined diff, timing, authorization and cleanup.
  SHA256 cb623ada783c6ba568e6274b832f03944dc83ce0691ebfca27f29485ffbc4fff.
- evaluations/runs/persistence_coder_storage.py.txt: exact candidate bytes.
- evaluations/runs/persistence_coder_assessment.json: independent static checks.
- evaluations/runs/persistence_coder_tests.log and persistence_coder_test_status.json:
  **65/65 focused trusted tests passed** under fresh regression readiness.
  No full-suite or candidate-test result is claimed.

Generation authorization expired; all five protected source snapshots matched,
temporary staging was empty and default execution remained disabled. No Docker
jobs ran; no fresh Docker isolation or inventory claim is made for this stage.
Qwen3 remains the default. No source permissions or execution policies changed.

## Next useful step

Prepare the smallest exact-hash validation binding review for this storage.py
candidate, reusing the unchanged nine storage cases/eleven calls. The existing
hand-authored profile does not authorize these new bytes. Obtain any required
binding-policy approval before extending it, then separate approval for Docker
execution after fresh mandatory isolation checks. Preserve the save-error caveat.
No further generation is needed to decide whether this exact correction works
under the existing fixed acceptance cases. Source application remains separate.
