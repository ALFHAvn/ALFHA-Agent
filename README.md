# ALFHA Agent

ALFHA Agent is a local, human-reviewed Python coding assistant for Windows.
Give it a task and an explicit file scope. It uses Ollama to propose edits in
a disposable Git workspace and gives you a diff and diagnostics to review.

**Project status:** ALFHA has delivered small Python changes under supervision.
First-pass correctness varies, especially when a task has several edge cases.

[Quickstart](#start-here) · [Workflow guides](docs/README.md) ·
[Pilot results](pilots/README.md) · [Roadmap](DEVELOPMENT_ROADMAP.md)

## Start here

Use Windows x64, CPython 3.12, and Git. From the ALFHA Agent checkout, run:

```powershell
python --version
python -m venv .venv
.venv\Scripts\python.exe -B -m pip install --only-binary=:all: --require-hashes -r requirements.txt
.venv\Scripts\python.exe -B -m pip check
```

Confirm Python reports 3.12.x before creating the environment. If you already
have a working `.venv`, reuse it. The [dependency manifest](requirements.txt)
pins the Windows x64 wheels.

### Preview a coding task offline

Choose a small Python task in an existing Git repository. Use the
[task template](docs/usage/CODING_REVIEW.md#1-write-an-explicit-task-file) to
specify the behavior, authorized files, and complete function ranges. Keep
the authorized source files clean and save the request as `my_task.json`.

```powershell
.venv\Scripts\python.exe -B -m coding_review my_task.json
```

The default command previews the authorized source and request, saves a report,
and discards temporary staging. It works without Ollama or Docker. Use
[`--selected-source`](docs/usage/CODING_REVIEW.md#select-an-existing-statement-or-body-region-explicitly)
when the task calls for an exact statement or function-body range.

## How the workflow works

| Step | What ALFHA does |
| --- | --- |
| Prepare | Record requirements, authorized files, editable regions, and source identity. |
| Generate | With explicit approval, send one bounded request to local Ollama. The default model is `qwen3:4b`. |
| Stage | Validate the structured proposal and apply accepted edits atomically in temporary Git staging, with a six-operation ceiling. |
| Review | Save the diff, candidate hashes, and diagnostics. Parsing and compilation checks establish structural validity. |
| Verify | With separate approval, grade supported candidates against fixed cases in a restricted Docker environment. |

The review workflow leaves original files untouched. Functional execution and
any source delivery require separate approval. Use the
[scoped review guide](docs/usage/CODING_REVIEW.md) for live request confirmation
and the [interactive guide](docs/usage/INTERACTIVE_REVIEW.md) for the older
interactive entry point.

## What has worked

- **Restock pack-size:** 14/14 functional cases passed and the approved change
  reached a local Git checkpoint. [Pilot result](pilots/restock/PACK_SIZE_REVIEW.md#pack-size-candidate-functional-result)
- **Time-window coverage:** 8/8 functional cases passed and the approved change
  reached a local Git checkpoint. [Pilot result](pilots/coverage_summary/REVIEW.md#approved-functional-result)
- **Deadline selection:** The task remained incomplete after three proposals.
  The last correction excluded completed tasks but lost safe handling of
  missing dates. [Pilot findings](pilots/deadline_summary/ELIGIBILITY_REVIEW.md#approved-follow-up-result)

See the [pilot index](pilots/README.md) for more examples and how each result
was validated.

## Public snapshot

This publication includes the reorganized source and workflow guides. Machine-bound benchmark plans and the private development archive are kept locally. Some historical regression cases depend on those files.

## Development

Run the offline smoke checks from the repository root:

```powershell
.venv\Scripts\python.exe -B -m regression_check --public-smoke
```

This checks test discovery, tool schemas, review diagnostics, and mocked
transport behavior with the files included in the public snapshot. The
full regression command, `python -B -m regression_check`, also requires the
local benchmark plans described above.

Regression tests run behind a resource check. Live generation needs at least
4 GiB of available RAM and 10 GiB of Windows commit headroom. Regression and
Docker workloads require 2 GiB and 4 GiB. Keep those workloads serialized.
See the [roadmap](DEVELOPMENT_ROADMAP.md) and
[repository layout and evidence-retention guide](docs/REPOSITORY_LAYOUT.md).
