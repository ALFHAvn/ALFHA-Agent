# Disconnected storage AST prototype

`storage_scope_prototype.inspect_storage_syntax(source)` accepts explicit text and
returns diagnostics only. It does not read source files, create worker programs,
register task profiles, expose helper objects, create grants or execute/compile
candidate bytecode. ast.parse performs AST-only parsing. The active evaluator
does not import or call this prototype. No global AST/call allowlists changed.

## Scope

Require one top-level complete_task(path, task_id), optionally preceded by a module
docstring. No decorators, defaults, annotations, async/nested functions, imports,
attributes, methods or unsupported AST nodes. The narrow prototype permits only
simple assignment, if/for, returns and plain data operations needed by the reference
function; it is deliberately smaller than the existing pure-function profile.

Calls may name only load_tasks, save_tasks, len, bool, list or dict. Helper names
may occur only as direct callees, never as values, container items, arguments,
aliases or attribute receivers. Helper calls require fixed positional arity and
the exact path parameter as first argument. Keyword/starred calls are rejected.
No path coercion, literal path, alias or normalization is accepted. Runtime token
type/value enforcement is still absent and must be independently implemented and
reviewed before any capability can exist.

Helper names, pure call names and path cannot be rebound, including ordinary
assignments, loop/comprehension targets, nested function names or arguments. The
exact primary path argument is the necessary exception. Unsupported binding
constructs fail rather than being rewritten. Source limits are 100,000 UTF-8 bytes
and 5,000 AST nodes; malformed text or limit failures return diagnostics.

Returned fields deliberately use accepted_syntax, not execution policy approval.
execution_authorized, generation_authorized and application_authorized are always
false. Runtime security and functional correctness remain not_verified. Missing
save calls, wrong return types or incorrect algorithms may still pass structure.
No runtime name resolution, type/dataflow proof, source authentication, compiler
equivalence or filesystem containment guarantee is supplied by this prototype.

## Actual validation

50/50 focused regressions passed: eight new prototype tests plus existing
functional-worker and Task Manager preparation coverage. They exercise positive
reference syntax, helper extraction/aliasing, protected bindings, indirect calls,
reflection, path expressions/arity, keyword/starred calls, signature restrictions,
source/node limits, no file IO, AST-only compilation flags and active-policy
compatibility. No snippets or candidate functions execute. Full suite not run.

The first run passed 49/50; one test incorrectly expected a two-node AST to exceed
a two-node limit. The test was corrected to check the below-limit and exact-limit
boundaries without changing the prototype's limit semantics. Both logs remain:

- `evaluations/runs/storage_scope_prototype_tests.log`
- `evaluations/runs/storage_scope_prototype_final_tests.log`
- `evaluations/runs/storage_scope_prototype_evidence.json`

Seven corpus examples are rejected by the prototype. claimed_pass_result remains
permitted syntax because a plain returned dictionary is data; future trusted
grading must reject its wrong type. It is not a passed result or authority. The
hand-authored reference is syntax-accepted but unexecuted. Current global policy
still rejects storage helper calls and task creation still rejects the unknown
storage profile. No Docker jobs, generation or profile changes occurred.

## Next boundary

Review the prototype's intentionally narrow coverage, then specify pure-data
validation contracts for logical tokens, JSON bounds and wrapper observations.
Do not expose real helpers, install wrappers in candidate globals, register a
storage task or connect this accepted_syntax flag to execution. Namespace safety,
trusted observations, path containment and actual Docker behavior remain separate
unverified gates in STORAGE_SECURITY_REVIEW.md. Any future runtime integration
requires its separate security review and execution authorization.
