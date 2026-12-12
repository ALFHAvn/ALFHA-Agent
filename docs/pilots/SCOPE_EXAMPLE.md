# Opt-in scope-preservation example

The latest Task Manager region proposal was applicable JSON but moved a public
function into another function and replaced a whole test module with methods.
This change adds a small worked example to the system instructions to make the
replacement boundary explicit. It does not repair or execute that candidate.

`build_region_request(..., include_scope_example=True)` and
`LiveRegionReview(..., include_scope_example=True)` explicitly select the example.
The default is False; non-boolean values are rejected. No CLI default, model,
historical request, frozen plan or task fixture is changed.

The example shows:

- Whole-function replacement: `def adjust(value):` begins at column zero, with
  its body indented below it. It must not become nested in the preceding function.
- Whole-test-module replacement: retain imports, class/setup, existing tests and
  any guard; append new methods inside the class. Methods alone are not a module.
- Body-only replacement: preserve the body's indentation without adding another
  function definition. Line arrays preserve their explicit whitespace; no automatic
  dedent, whitespace repair or trailing newline is supplied.

The miniature uses unrelated names and contains no actual region IDs, task
solution or operation document. Current task context and strict schema stay the
same. It is an instruction example, not expanded authorization or executable data.
`scope_example()` returns fresh data on each call.

## Binding and limits

Opt-in requests use prompt version `selected-regions-request-1-scope-example-1`.
Their payload and normalized-template digests change. The live route recomputes
the same explicit option before dispatch; changing the option after construction
fails the existing request/template check. Existing one-use confirmation, model
identity, memory, source, completion and staging checks are retained. No new grant
or automatic request is introduced. Old approvals cannot cover the changed prompt.

Against the previous normalized Task Manager payload, the example adds 1,210
serialized bytes (14,324 to 15,534). This comparison normalizes region IDs and is
not a fresh live request. Tokenizer count and runtime impact are unknown. Context,
response and operation bounds remain unchanged; oversized requests still fail.

## Review before any live trial

No live request or candidate execution ran for this change. An example can be
ignored or copied incorrectly. It does not address every observed failure, such
as missing persistence or incomplete new tests. APIs, baseline scaffolding and
task behavior still need separate review. No performance/reliability improvement
has been measured.

Next: use an explicitly scoped offline Task Manager fixture response to check the
full review path, including detection of missing persistence and incomplete test
assertions. Do not silently fix historical outputs. Only prepare another frozen
live request if that concrete review flow is useful, then request separate approval.

## Deterministic validation evidence

The initial focused run executed 47 tests: 46 passed and one new real-Git example
test failed because its source fixture was uncommitted. After committing that
disposable fixture, the affected request suite ran 10 tests with nine passing and
one failure: Windows text-mode writing had inserted CRLF into the line-array
fixture. The test now writes explicit LF bytes, as the supported protocol requires.
Neither dirty-file rejection nor strict newline handling was relaxed. Logs remain
separate in `evaluations/runs/scope_example_tests.log`,
`scope_example_corrected_tests.log` and `scope_example_lf_tests.log`.

Final affected-suite result: 10/10 passed in 32.098 seconds. The other 37 checks
passed in the initial run (mock HTTP route, checklist and advisory review). These
are overlapping runs, not 57 unique tests or a full regression-suite result.
The worked fixture stages two authorized files, preserves the top-level function
and baseline test structure, and discards staging without changing its source.
Mocked routes verify opt-in dispatch and rejection of a changed option before
dispatch; default request/schema/settings compatibility tests also passed.
