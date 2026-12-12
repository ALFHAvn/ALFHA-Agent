"""Small local CLI; completion is wired to the explicitly unfinished storage API."""
import argparse
from pathlib import Path

from storage import add_task, complete_task, load_tasks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', type=Path, default=Path('tasks.json'))
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('list')
    add = commands.add_parser('add')
    add.add_argument('title')
    complete = commands.add_parser('complete')
    complete.add_argument('task_id')
    args = parser.parse_args(argv)
    try:
        if args.command == 'add':
            print('Added: ' + add_task(args.file, args.title)['id'])
        elif args.command == 'list':
            for task in load_tasks(args.file):
                marker = 'x' if task['completed'] else ' '
                print(f"[{marker}] {task['id']} {task['title']}")
        elif complete_task(args.file, args.task_id):
            print('Completed: ' + args.task_id)
        else:
            print('Task not found: ' + args.task_id)
            return 1
        return 0
    except (OSError, ValueError, NotImplementedError) as exc:
        print(str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
