# Receipt requirement-to-code review

Offline review, 2026-11-02. This uses the existing saved-report findings workflow;
no new controller, policy, execution binding, generation or candidate repair.
The original acceptance.json remains unchanged and independent of model claims.

## Independent coverage of the preserved Coder candidate

Exact receipt SHA256:
`398cad497b79edbc9c4ccbbcff96c62a7df31b09cfd408bdea6a18225d6c0eec`.

| Fixed requirement | Retained code evidence | Review result |
| --- | --- | --- |
| Complete five-parameter make_receipt declaration | Function at line6; original parameters in order | Present statically |
| Exactly one pricing call with four original arguments | Direct return call at line8; original names/order, no branch | Present statically; no runtime observation |
| Original import/protected text unchanged | Existing import unchanged; another import added at line4 | Function-only/no-extra-import requirement FAILED |
| New dictionary, exactly six receipt keys | Returns pricing result directly; no dictionary construction | FAILED |
| Preserve arbitrary order_id in output | Parameter is unused; dependency does not accept it | FAILED |
| units from quote | Delegated pricing dictionary contains units | Appears delegated; full receipt contract still fails |
| net_cents = quote subtotal minus applied discount | No subtraction or net_cents field | FAILED |
| Charged shipping and total from quote | Pricing result contains those fields | Appears delegated; not a receipt |
| shipping_charged exact Boolean | No comparison or shipping_charged field | FAILED |
| Preserve input/quote, correct types and edge cases | No candidate execution authorized | Unexecuted; not awarded a functional pass |

This is a review of explicit source constructs against this task's fixed contract,
not a general AST proof system or a newly scored functional benchmark. The model's
checklist mentions six keys but the implementation does not construct them. Its
additional negative-input claims are outside the valid-input requirement and do
not replace independent acceptance. No automatic semantic grading is inferred
from either prose checklist or valid Python.

## Existing workflow, now applied to the actual failure

Three findings are attached to exact saved report/candidate identities using the
existing review_findings.bind_findings. They identify the extra import, wrong
return ownership/missing order_id, and missing subtraction/Boolean. Retained files:

- evaluations/runs/order_receipt_coder_owner_findings.json
- evaluations/runs/order_receipt_coder_requirement_review.txt

Read-only display from the project root:

```powershell
.venv\Scripts\python.exe -B -m review_report evaluations/runs/order_receipt_coder_native_report.json --summary --findings evaluations/runs/order_receipt_coder_owner_findings.json
```

A finding is a human-selected note, not authenticated truth or execution authority.
It is rejected if the saved report/candidate changes. Embedded report assertions
and model plans are not selected as grading criteria. A clean static review remains
human-review-required; no implicit task approval or correction request is created.

## Small practical development decision

Stop model trials on this failed draft. The requirement-to-code gap is now explicit:
API delegation and output construction have different owners. For future normal
coding tasks, specify which dependency results to reuse and which return fields
must be constructed; review each required output against actual code before any
execution request. Reuse this short coverage table rather than creating another
planning schema, validator framework or model-generated grading contract.

Do not provide a hand-fixed receipt as an independent ALFHA success. No execution
binding is useful for this invalid contract. Any future model experiment requires
its own bounded proposal and approval; none is prepared or authorized here.

## Actual checks

86/86 focused saved-review/static-diagnostic tests passed in0.268s after regression
resource readiness passed, under workload exclusion. New regression pins the exact
Coder source above: compilation passes while requirements remain unverified,
explicit findings appear in the summary, forged embedded acceptance is ignored,
changed reports are rejected, and the saved report is not mutated. No model/code
execution or source access occurs in this regression. Full suite was not rerun;
production code and security policies are unchanged.

## Everyday review visibility

The normal --summary display now reserves a separate section for explicitly
selected, report/hash-bound requirement findings. Up to five findings show their
file/line, problem and requested change; a count directs users to --checklist for
additional findings. They no longer disappear behind ten earlier general notes.
Terminal escaping and length bounds remain in place. These caller notes are still
not authenticated semantic truth, task acceptance or approval. Embedded findings
remain unselected by default. No code is repaired or generated.

87/87 focused review/checklist tests passed in0.143s after readiness, including
six selected findings amid15 general errors and the exact receipt failure. The
initial new assertion expected unquoted strings and failed; it was corrected to
match the existing safe JSON-escaped display, then all tests passed. The actual
receipt summary was regenerated read-only to
`evaluations/runs/order_receipt_coder_visible_requirement_summary.txt`.
No full suite, model request, candidate execution or source application occurred.
