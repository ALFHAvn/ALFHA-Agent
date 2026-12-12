# Persistence correction: repeated semantic omission

One separately approved generation used the frozen correction plan at 862b402.
The request completed; the requested coding task did not. No retry followed.

## Observed result

- Response: 7.984 seconds; 2,247 prompt tokens and 245 generated tokens.
- Ollama timings: loading 3.727 s, prompt processing 0.813 s, generation 3.302 s.
- Complete stop response, no reported thinking content, valid proposal, one
  accepted isolated edit using 1/6 operations. No rejected edits.
- The resulting storage.py is byte-identical to the previous failed candidate:
  `eba6b38b7b7640ea6af718d3152414c1340461e060e668f16a983470f830be1e`.
  Fresh region identifiers mean this is not a claim of identical raw responses.
- AST parsing and compilation without execution passed. The complete function
  signature and authorized scope are preserved, but the matched branch sets
  completed=True and returns True without saving. Its only call is load_tasks.
  The added exception handler surrounds the loop, not the initial storage load.
- Static task completion failed. Functional correctness was not tested; zero
  candidate jobs or generated tests ran. Structural review readiness is not
  behavioral acceptance.

The exact prior function and missing-save feedback were present in the verified
request. This confirms that this response did not correct the identified omission;
it does not establish why the model ignored it. Transport, truncation, target
matching and operation exhaustion did not cause this failure. The effect of
disabled thinking, deterministic sampling or model capacity remains unverified.

## Evidence and checks

Ignored local evidence is retained separately from the earlier attempt:

- evaluations/runs/persistence_correction_live_results.json: request, response,
  timings, diff, candidate bytes, source snapshots and one-use expiry.
- evaluations/runs/persistence_correction_storage.py.txt: exact candidate snapshot.
- evaluations/runs/persistence_correction_assessment.json: independent static
  criteria, existing requirement diagnostics, hashes and source/staging checks.
- evaluations/runs/persistence_correction_post_status.json and
  persistence_correction_post_tests.log: **65/65** focused trusted tests passed,
  under the unchanged regression resource screen. No full-suite claim is made.

All five protected source snapshots matched and temporary Git staging was empty.
Generation authorization expired. No source application, Docker candidate job,
default-model change or security-policy change occurred.

## Next decision

Do not spend functional execution approval on code visibly lacking persistence,
or automatically repeat a feedback prompt. Preserve the standard and bounded-direct
profiles. The next useful experiment should test one specific strategy difference
(for example bounded reasoning versus bounded-direct) against this same requirement,
with fresh approval, unchanged resource gates and independent acceptance. This is
a proposal for review, not an authorized or prepared model invocation. Meanwhile
reuse the existing completeness diagnostics; no new evaluation framework is needed.
