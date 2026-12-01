"""Дымовые тесты TaskBoard."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.analyzers import TaskBoard, compute_stats  # noqa: E402
from tasktracker.factories import (  # noqa: E402
    create_priority_filter, create_status_filter)

TASKS = [
    {"title": "Задача 1", "priority": 3, "status": "open", "days_left": 6},
    {"title": "Задача 2", "priority": 5, "status": "done", "days_left": 2},
    {"title": "Задача 3", "priority": 5, "status": "open", "days_left": 1},
    {"title": "Задача 4", "priority": 2, "status": "done", "days_left": 5},
]

class TestTaskBoard(unittest.TestCase):
    def test_call_mutates_board_and_records_history(self):
        board = TaskBoard(TASKS)
        board(create_priority_filter(4))
        board(create_status_filter("open"))
        self.assertEqual(len(board), 1)
        self.assertEqual(board.history(),
                         ["priority_filter(4)", "status_filter(open)"])

    def test_str_shows_titles(self):
        text = str(TaskBoard(TASKS))
        self.assertTrue(text.startswith("TaskBoard:"))
        self.assertIn("Задача 1", text)
        self.assertNotIn("Задача 4", text)

    def test_constructor_copies_input(self):
        source = list(TASKS)
        board = TaskBoard(source)
        board(create_priority_filter(5))
        self.assertEqual(len(source), 4)

    def test_compute_stats(self):
        stats = compute_stats(TASKS)
        self.assertEqual(stats["count"], 4)
        self.assertEqual(stats["priority_range"], (2, 5))
        self.assertEqual(stats["days_left_range"], (1, 6))
        self.assertEqual(stats["by_status"], {"open": 2, "done": 2})

if __name__ == "__main__":
    unittest.main()