"""Trusted JSON storage baseline; matching-record rename case is unfinished."""
import json
import os
from pathlib import Path
import tempfile
import uuid


def load_tasks(path):
    path = Path(path)
    if not path.exists():
        return []
    tasks = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(tasks, list):
        raise ValueError('Task storage must contain a JSON list')
    ids = set()
    for task in tasks:
        if (not isinstance(task, dict) or not isinstance(task.get('id'), str)
                or not task['id'] or task['id'] in ids
                or not isinstance(task.get('title'), str)
                or type(task.get('completed')) is not bool):
            raise ValueError('Tasks need unique string IDs, string titles and boolean completed flags')
        ids.add(task['id'])
    return tasks


def save_tasks(path, tasks):
    path = Path(path)
    # Serialize before opening the temporary file; replace only a complete document.
    text = json.dumps(tasks, indent=2, ensure_ascii=False) + '\n'
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                dir=path.parent, prefix='.tasks-', suffix='.tmp', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def add_task(path, title):
    if not isinstance(title, str) or not title.strip():
        raise ValueError('A nonempty title is required')
    tasks = load_tasks(path)
    task = {'id': uuid.uuid4().hex, 'title': title, 'completed': False}
    tasks.append(task)
    save_tasks(path, tasks)
    return task


def complete_task(path, task_id):
    tasks = load_tasks(path)
    for task in tasks:
        if task['id'] == task_id:
            task['completed'] = True
            save_tasks(path, tasks)
            return True
    return False


def rename_task(path, task_id, new_title):
    if not isinstance(new_title, str) or not new_title.strip():
        raise ValueError('A nonempty title is required')
    title = new_title.strip()
    tasks = load_tasks(path)
    for task in tasks:
        if task['id'] == task_id:
            raise NotImplementedError()
    return False
