"""Inventory checks only; never collect ignored runners or execute candidates."""
from pathlib import Path
import unittest

from regression_check import MODULES


class RegressionInventoryTests(unittest.TestCase):
    def test_all_active_tests_are_explicitly_listed(self):
        root = Path(__file__).resolve().parent.parent
        active = {path.stem for path in root.glob('test_*.py')}
        active.remove('test_agent_before_evaluation')
        active.update(f'tests.{path.stem}' for path in (root / 'tests').glob('test_*.py'))
        self.assertEqual(set(MODULES), active,
                         'Update the explicit trusted regression inventory when adding tests')

    def test_historical_copy_and_nested_runners_are_not_collected(self):
        self.assertNotIn('test_agent_before_evaluation', MODULES)
        self.assertNotIn('tests.test_agent_before_evaluation', MODULES)
        for name in MODULES:
            module = name.removeprefix('tests.')
            self.assertTrue(module.startswith('test_') and module.isidentifier(), name)

    def test_each_module_runs_once(self):
        self.assertEqual(len(MODULES), len(set(MODULES)))


if __name__ == '__main__':
    unittest.main()
