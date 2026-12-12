Task Manager rename pilot

Trusted CLI: python main.py --file tasks.json rename TASK_ID "New title"
Global --file stays before the subcommand. The model edits only the matching
record block of storage.rename_task; no CLI or test authoring.
The existing completion/storage code is reference, not a new model success.
