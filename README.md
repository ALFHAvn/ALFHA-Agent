# ALFHA Agent

ALFHA Agent is a local Python coding assistant for Windows. Give it a small task and an explicit file scope. It asks Ollama for a structured edit, validates the proposal in disposable Git staging, and shows a diff for human review.

## What this branch supports

- Review-only editing for existing, authorized files in a Git repository.
- One explicitly confirmed local generation request using the default model, `qwen3:4b`.
- A six-operation limit, exact replacement matching, and static validation.
- Saved reports for reviewing the proposed changes. The original repository remains untouched.

Static checks can show whether code parses and matches the selected scope. Behavioral correctness needs separate verification.

## Start with the review guide

The review workflow requires Windows, Python, Git, and local Ollama. From an existing project virtual environment, start the scope prompt:

```powershell
.venv\Scripts\python.exe -B main.py --review
```

Use a small disposable project and review the exact scope before confirming any model request. The [interactive review guide](INTERACTIVE_REVIEW.md) explains input, confirmation, and limitations. The [pilot walkthrough](REVIEW_PILOT.md) shows how a task is scoped.

## Development

- [Coding workflow](CODING_WORKFLOW.md)
- [Isolated Git checkpoints](GIT_CHECKPOINTS.md)
- [Evaluation history](evaluations/README.md)
- [Development roadmap](DEVELOPMENT_ROADMAP.md)
