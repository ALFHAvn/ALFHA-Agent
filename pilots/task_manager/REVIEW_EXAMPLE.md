# Offline Task Manager review walkthrough

`review_example.json` is a hand-authored fixture, not a model response or an
approved source change. It contains replacement lines for the whole completion
function and new unittest methods to append to the trusted baseline. It is not
sent to the model and does not modify the pilot's original four files.

The disposable-Git regression composes the explicit reference test module by
retaining its imports, class/setup, existing tests and guard, adding the one
permitted import and six test methods. Temporary fixture files use explicit LF
bytes and are committed before review, respecting the existing source checks.
The unchanged version-3 resolver stages two authorized region edits atomically,
runs static checks and discards its workspace. Neither candidate modules nor
their tests are imported, compiled or executed.

| Hand-authored variant | Static staging | Scaffold preservation | Explicit whole-test AST contract | Implementation review |
| --- | --- | --- | --- | --- |
| Reference | Ready for review | Passes structure only | Matches selected reference | Still unverified; inspect every effect |
| Save call removed | Ready for review | Passes structure only | Matches selected reference | Missing persistence in this exact fixture |
| Persisted-state assertion removed | Ready for review | Passes structure only | Fails selected contract | Still unverified |

The save-call observation is an inspection of this known fixture, not a production
semantic validator. A different implementation could persist indirectly, and a
present call could be unreachable or incorrect. The generic checklist correctly
leaves implementation correctness unverified in all three cases. No passing
contract or staging flag becomes acceptance, execution permission or source-write
permission.

## What the reference tests ask for

- Successful exact-ID completion with reload expected to show completed=True,
  preserving title, unknown fields, unrelated tasks and ordering.
- Repeated completion returning True with unchanged completed state.
- Case-sensitive and missing-ID behavior preserving existing bytes.
- Absent storage remaining absent after the call.
- Invalid JSON and invalid storage shape raising without modifying bytes.

These are static review expectations, not observed runtime outcomes. The test
module already supplies temporary storage through its preserved setup. It is not
a hidden test suite, production policy or replacement for any historical model
output or benchmark fixture.

## Practical review sequence

1. Inspect the exact authorized diff and parse errors first.
2. Check public function scope and existing test scaffolding.
3. Compare new tests against explicitly selected owner expectations; inspect their
   after-state assertions, not just their names or return-value assertions.
4. Review persistence, data preservation and error handling in the implementation.
5. Leave behavior unverified until separately authorized isolated execution can
   establish it. Human acceptance and source application remain separate decisions.

`test_task_manager_review_example.py` performs this offline walkthrough with the
existing adapter/checklist. Test-owned repositories and reports are discarded by
the fixture teardown; logs under `evaluations/runs/` retain the actual test outcome.

Validation: 41/41 focused regressions passed in 31.197 seconds, including one
real-Git test with three variant subtests plus existing checklist, AST-note and
preparation checks. Full suite not run. Evidence:
`evaluations/runs/task_manager_review_example_tests.log` and the corresponding
readiness JSON. This is deterministic controller validation, not measured model
performance or a functional candidate result.
