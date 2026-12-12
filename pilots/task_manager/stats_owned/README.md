# Disposable owned stats integration scaffold

main.py is trusted hand-authored wiring, not a model success: it calls register_stats(commands) before parse_args, and dispatches stats to print_stats(load_tasks(args.file)) inside the original error handler. Existing parser setup and add/list/complete remain read-only. Both hooks are deliberately unfinished. Storage completion remains an existing deliberate stub.

Only complete functions in stats_commands.py and stats_output.py may change. No end-to-end functionality is claimed without separately authorized functional execution.
