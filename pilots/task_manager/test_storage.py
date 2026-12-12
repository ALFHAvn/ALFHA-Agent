"""Trusted baseline tests; completion tests will be proposed separately by ALFHA."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

import main as cli
from storage import add_task, load_tasks, save_tasks


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory(prefix='task-manager-baseline-')
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'tasks.json'

    def test_missing_storage_is_empty_without_creating_file(self):
        self.assertEqual(load_tasks(self.path), [])
        self.assertFalse(self.path.exists())

    def test_add_persists_unique_ids_and_exact_titles(self):
        first = add_task(self.path, ' First task ')
        second = add_task(self.path, 'Second task')
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(first['title'], ' First task ')
        self.assertFalse(first['completed'])
        self.assertEqual(load_tasks(self.path), [first, second])

    def test_round_trip_preserves_unknown_fields_and_order(self):
        tasks = [{'id': 'b', 'title': 'B', 'completed': False, 'extra': {'priority': 2}},
                 {'id': 'a', 'title': 'A', 'completed': True}]
        before = copy.deepcopy(tasks)
        save_tasks(self.path, tasks)
        self.assertEqual(load_tasks(self.path), before)
        self.assertEqual(tasks, before)
        self.assertEqual(list(Path(self.folder.name).glob('.tasks-*.tmp')), [])

    def test_blank_title_does_not_modify_storage(self):
        add_task(self.path, 'Keep')
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            add_task(self.path, '  ')
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_storage_is_rejected_without_changes(self):
        for text in ('{', '{}', '[{"id":"x"}]',
                     json.dumps([{'id':'x','title':'A','completed':False}] * 2)):
            self.path.write_text(text, encoding='utf-8')
            with self.assertRaises(ValueError):
                load_tasks(self.path)
            self.assertEqual(self.path.read_text(encoding='utf-8'), text)

    def test_cli_add_and_list(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(['--file', str(self.path), 'add', 'Buy milk']), 0)
            self.assertEqual(cli.main(['--file', str(self.path), 'list']), 0)
        self.assertIn('Added:', output.getvalue())
        self.assertIn('[ ]', output.getvalue())
        self.assertIn('Buy milk', output.getvalue())


if __name__ == '__main__':
    unittest.main()
