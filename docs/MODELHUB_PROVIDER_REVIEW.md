# Optional ModelHub provider review

This review uses the local ModelHub Git objects at `406a8d0`. Agent and ModelHub
have separate repositories and processes. Direct Ollama remains the default
provider for Agent.

| Agent requirement | ModelHub at `406a8d0` |
| --- | --- |
| Local generation with an explicit model | `POST /api/generate/local` accepts `model` and `prompt` and checks that the requested model is installed locally. |
| Exact region schema and generation options | The local endpoint forwards `model`, `prompt`, and `stream: false` to Ollama `/api/generate`. It has no fields for Agent's nested schema, `num_ctx`, `num_predict`, or `think`. The JSON endpoint accepts only a flat contract of required string fields. |
| Completion evidence | The Ollama provider checks `done` and returns the text. The public envelope carries request ID, model, text, duration, status, and error. It omits `done_reason` and token counts. |
| Fixed local route | `/api/routing/generate-local` disallows cloud generation and selects the model from a routing profile. The first experiment should use the explicit-model local endpoint to keep routing out of the comparison. |

The current API cannot enforce the Agent generation budget and cannot supply
the completion evidence its structured validator requires. An adapter should
reject this contract before dispatch. Mapping `SUCCESS` to `done_reason=stop`,
or embedding the schema and token limit in the prompt, would lose those checks.
The minimum compatible contract needs an explicit local generation request that
carries the existing schema and bounded options and returns the actual upstream
completion metadata. It also needs evidence linking the installed model check
to the upstream that handles generation. Any server-side work belongs to
ModelHub and needs its own scope.

After the Docker change is approved and verified, the Agent-side proposal is one
optional provider at the existing region-request dispatch boundary. Bind the
provider, fixed loopback endpoint, request digest, and model identity to the
one-use confirmation. Keep the existing response size and timeout limits and
feed the returned text and completion evidence through the same validator and
temporary review workflow. Send only the scoped prompt and generation controls.
The provider receives no Agent tool interface. Connection errors, HTTP errors,
timeouts, and malformed responses consume the attempt without fallback.

Offline tests should exercise a compatible synthetic success envelope and the
published incompatible contract, including absent stop reason, wrong model,
malformed content, oversized output, connection failure, and timeout. The
incompatible contract must yield zero dispatches. Every error after dispatch
must leave the transport with one consumed request and no staging handoff.

The proposed first live experiment, once compatibility is verified, is one
generation-only request on a disposable synthetic Python task with one editable
region and a fixed local model. Confirm the exact outbound request, upstream
completion evidence, request count, response validity, scope of the staged diff,
and staging cleanup. A timeout ends the experiment. Existing direct Ollama
results remain the baseline. This experiment requires a frozen request and
separate user approval.

## Docker prerequisite

The reviewed ownership patch still passes `git apply --check` at Agent commit
`2874246`. Its preserved scratch run passed 111 focused tests. Applying the patch
changes readiness and destructive-operation rules and therefore awaits the
separate Docker approval. See [Docker ownership review](DOCKER_OWNERSHIP_REVIEW.md).
