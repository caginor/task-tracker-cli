"""Класс-доска задач TaskBoard и статистика по задачам."""
from collections import Counter
from typing import Any, Dict, Iterable, List

from ..factories import Task, TaskFilter

class TaskBoard:
    """Доска задач: хранит задачи и применяет к ним фильтры."""

    def __init__(self, tasks: Iterable[Task]) -> None:
        self._tasks = list(tasks)
        self._history: List[str] = []

    def __call__(self, filter_func: TaskFilter) -> "TaskBoard":
        """Применяет фильтр, мутирует доску и записывает имя фильтра."""
        self._tasks = filter_func(self._tasks)
        self._history.append(filter_func.__name__)
        return self

    def __len__(self) -> int:
        return len(self._tasks)

    def __str__(self) -> str:
        first_three = self._tasks[:3]
        titles = []
        for task in first_three:
            titles.append(task["title"])
        return "TaskBoard: " + ", ".join(titles)

    @property
    def tasks(self) -> List[Task]:
        """Текущий список задач (копия)."""
        return list(self._tasks)

    def history(self) -> List[str]:
        """Возвращает список имён применённых фильтров."""
        return self._history

def compute_stats(tasks: List[Task]) -> Dict[str, Any]:
    """Сводная статистика: количество, диапазоны, распределение по статусам."""
    priorities = [task["priority"] for task in tasks]
    days = [task["days_left"] for task in tasks]
    return {
        "count": len(tasks),
        "priority_range": (min(priorities), max(priorities)) if tasks else None,
        "days_left_range": (min(days), max(days)) if tasks else None,
        "by_status": dict(Counter(task["status"] for task in tasks)),
    }