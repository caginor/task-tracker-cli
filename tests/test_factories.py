"""Дымовые тесты фабрик фильтров."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.factories import (  # noqa: E402
    create_deadline_filter, create_pipeline, create_priority_filter,
    create_status_filter)

TASKS = [
    {"title": "Задача 1", "priority": 3, "status": "open", "days_left": 6},
    {"title": "Задача 2", "priority": 5, "status": "done", "days_left": 2},
    {"title": "Задача 3", "priority": 5, "status": "open", "days_left": 1},
    {"title": "Задача 4", "priority": 2, "status": "done", "days_left": 5},
]

def titles(tasks):
    return [task["title"] for task in tasks]

class TestFactories(unittest.TestCase):
    def test_priority_filter(self):
        result = create_priority_filter(4)(TASKS)
        self.assertEqual(titles(result), ["Задача 2", "Задача 3"])

    def test_status_filter(self):
        result = create_status_filter("open")(TASKS)
        self.assertEqual(titles(result), ["Задача 1", "Задача 3"])

    def test_deadline_filter(self):
        result = create_deadline_filter(2)(TASKS)
        self.assertEqual(titles(result), ["Задача 2", "Задача 3"])

    def test_empty_input(self):
        self.assertEqual(create_priority_filter(10)([]), [])

    def test_closures_are_independent(self):
        f1 = create_priority_filter(2)
        f2 = create_priority_filter(5)
        self.assertEqual(len(f1(TASKS)), 4)
        self.assertEqual(len(f2(TASKS)), 2)

    def test_pipeline_applies_left_to_right(self):
        pipeline = create_pipeline([
            create_priority_filter(3),
            create_status_filter("open"),
            create_deadline_filter(3),
        ])
        self.assertEqual(titles(pipeline(TASKS)), ["Задача 3"])

    def test_filter_name(self):
        self.assertEqual(create_status_filter("open").__name__,
                         "status_filter(open)")

if __name__ == "__main__":
    unittest.main()