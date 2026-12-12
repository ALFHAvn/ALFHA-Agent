# Storage capability design review — integration blocked

Date: 2026-10-25. Reviewed `STORAGE_HARNESS_DESIGN.md` against the current AST
validator, worker namespace, request builder and host grader. No candidate code
was executed. No Docker jobs, generation, runtime-profile changes or source
application occurred. This is an internal offline review, not an independent
penetration test, authenticated approval or security certification.

## Decision

Follow-up: `STORAGE_SYNTAX_PROTOTYPE.md` records a disconnected static prototype
and its deterministic tests. It creates no capabilities and does not approve the
runtime design or change the integration decision below.

Do not integrate storage capabilities into the worker or authorize execution yet.
The design identifies appropriate boundaries, but its critical helper-reference,
path-capability and observation-integrity enforcement does not exist. A small
offline-only validator prototype could make the AST requirements testable before
any worker change. Such a prototype must remain disconnected from execution and
must not change global PURE_CALLS, candidate globals or registered task IDs.

## Confirmed static observations

Eight hand-authored snippets in `storage_capability_review_cases.json` were passed
only to the existing `validate_source` AST checker using a diagnostic signature.
The current checker accepted five: helper aliasing into a builtin name, returning
a helper name, storing a helper in a container, using its name as a comprehension
binding, and returning a dictionary claiming success. It rejected direct helper
reassignment/call, reflection and a direct wrong-path helper call.

These counts are observations of **current syntax policy**, not successful
attacks, safe storage execution, or tests of an implemented future profile. The
current candidate namespace contains no load_tasks/save_tasks helpers, and request
creation for task_manager_completion still fails with
`Unknown preserved-candidate task ID`. Unknown names can pass AST validation but
would not thereby gain objects or permissions. No snippet was executed to inspect
its runtime result. Do not report a namespace escape from these observations.

The finding is narrower: adding helper names to the call whitelist and installing
wrapper functions alone would not implement the proposed capability boundary.

## Required design refinements and evidence

| Boundary | Required rule/evidence before integration | Current status |
| --- | --- | --- |
| Helper references | Reserved helper Name loads only as the exact callee of a direct call; no value use, alias, container, argument passing or attribute receiver | Not implemented |
| Helper bindings | Reject all reserved bindings, including arguments, assignments, augmented assignments, loop/comprehension targets and function names; reject unsupported scopes rather than infer safety | Not implemented |
| Calls | Fixed positional arity, no starred/keyword arguments; exact logical-token type/value checked at runtime for every call | Not implemented |
| Namespace | No modules, full builtins, emit/request/grading objects or helper-private globals in candidate namespace; forbidden reflection and exception/frame paths must remain inaccessible | Unverified for proposed helpers |
| Storage | One fixed bootstrap-owned file; bounded plain JSON input/output, helper call count, identity/link checks and private directory lifecycle | Not implemented |
| Source/profile identity | Whole-module hash and authorized-range integrity checked before exact function extraction; helper/bootstrap/profile/cases pinned in both request and execution verification | Not implemented |
| Grading | Observe actual file bytes/existence and exact return type independently of candidate claims; no returned pass/fail fields trusted | New storage protocol absent |
| Isolation/cleanup | Existing container limits unchanged; fresh behavioral probes and trusted integration demonstrate runtime limits, abort behavior and verified absence | No new runtime evidence |

All bindings matter, not just `Assign` targets. The corpus comprehension case
illustrates why a name may be locally rebound without looking like an ordinary
assignment. Checking only that a Call's name is allowlisted cannot establish which
object it refers to if that name can be rebound. The future guard should reject
unsupported forms rather than silently normalize them.

Reserved helper references appearing as data must fail even when the surrounding
call is otherwise permitted. Example: `sum = load_tasks; sum(path)` would use a
builtin name for a capability alias if wrappers were exposed. This is a future
guard requirement; current globals supply no load_tasks object to alias.

## Grading-integrity constraints

The existing worker uses separate candidate globals, plain-data results, ordered
frames and host-side grading. These are useful architecture, not a proof for a
new profile. Python wrapper objects possess private namespaces; a new profile
must show that candidate syntax cannot obtain those objects as values or reach
their attributes, callback frames or modules. No unaudited callback/object type
may cross into candidate data. A same-UID child process would not solve that by
itself. If enforcement cannot be demonstrated, do not expose the wrappers.

The `claimed_pass_result` snippet illustrates a different boundary: candidate
return values are data, not observation frames. A dictionary saying passed must
fail an expected exact-bool return contract. The bootstrap must collect filesystem
observations after control returns; it cannot accept candidate-supplied bytes or
claims as the real file state. Malformed/extra/missing frames must fail closed.

No expected answers or grading callbacks belong in candidate globals. Compile
trusted/candidate fragments using synthetic names rather than host filenames,
and bound/sanitize diagnostics so bootstrap errors cannot disclose host paths.
Ordinary candidate exceptions should be classified without exposing live traceback
or frame objects. Non-finite JSON values, excessive integer/string/container sizes
and candidate coercion hooks need explicit rejection before helper serialization.

The real helper's atomic replacement creates and removes temporary files. Identity
checks must account for this intentional target replacement without relaxing
directory/link containment. No candidate-chosen path resolution, symlink fallback
or broad temporary-directory cleanup is acceptable.

## Next safe implementation scope

Prototype only a data-to-diagnostics AST guard in isolation, with mocked/static
tests. It must create no worker program, execution grant, container or source
write, and must not register an executable profile. Test positive direct-call
syntax, every corpus rejection requirement, reserved bindings in every supported
AST context, bounds, invalid syntax and unrelated pure-profile compatibility.
Treat passing that prototype as static validation only. The wrappers and runtime
grading remain separate, unverified work requiring review before integration.

Do not execute the hand-authored draft or historical model candidates during
this work. No broad benchmarks are needed to answer these specific design questions.

## Evidence and limits

`evaluations/runs/storage_capability_security_review.json` retains the actual AST
diagnostics, corpus digest, unregistered-task rejection and explicit no-execution
status. The corpus is tracked for review; its future requirements are not observed
runtime outcomes. No regression suite or integration/security probes ran in this
documentation/data-only step. The previous 42/42 compatibility regressions remain
historical. Candidate behavior, wrapper security and Docker isolation for this
proposed extension remain unverified. Original storage rejection stays in force.
