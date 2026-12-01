"""Дымовые тесты TaskPipeline."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.factories import (  # noqa: E402
    create_deadline_filter, create_priority_filter, create_status_filter)
from tasktracker.pipeline import TaskPipeline  # noqa: E402

TASKS = [
    {"title": "Задача 1", "priority": 3, "status": "open", "days_left": 6},
    {"title": "Задача 2", "priority": 5, "status": "done", "days_left": 2},
    {"title": "Задача 3", "priority": 5, "status": "open", "days_left": 1},
    {"title": "Задача 4", "priority": 2, "status": "done", "days_left": 5},
]

def make_filters():
    return [create_priority_filter(4), create_status_filter("open"),
            create_deadline_filter(3)]

class TestTaskPipeline(unittest.TestCase):
    def test_process_applies_filters_in_order(self):
        pipeline = TaskPipeline(make_filters(), verbose=False)
        result = pipeline.process(TASKS)
        self.assertEqual([t["title"] for t in result], ["Задача 3"])

    def test_default_prints_steps(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            TaskPipeline(make_filters()).process(TASKS)
        self.assertIn("priority_filter(4)", buffer.getvalue())

    def test_silent_mode_prints_nothing(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            TaskPipeline(make_filters(), verbose=False).process(TASKS)
        self.assertEqual(buffer.getvalue(), "")

    def test_on_step_callback(self):
        steps = []
        pipeline = TaskPipeline(make_filters(), verbose=False,
                                on_step=lambda name, res: steps.append(
                                    (name, len(res))))
        pipeline.process(TASKS)
        self.assertEqual(steps, [("priority_filter(4)", 2),
                                 ("status_filter(open)", 1),
                                 ("deadline_filter(3)", 1)])

    def test_len_and_iter(self):
        filters = make_filters()
        pipeline = TaskPipeline(filters)
        self.assertEqual(len(pipeline), 3)
        self.assertEqual(list(pipeline), filters)

if __name__ == "__main__":
    unittest.main()