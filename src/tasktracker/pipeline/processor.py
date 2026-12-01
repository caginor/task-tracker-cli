"""Класс-конвейер TaskPipeline."""
from typing import Callable, Iterable, Iterator, List, Optional

from ..factories import Task, TaskFilter

StepCallback = Callable[[str, List[Task]], None]

class TaskPipeline:
    """Конвейер: последовательно применяет фильтры к списку задач."""

    def __init__(self, filters: Iterable[TaskFilter], verbose: bool = True,
                 on_step: Optional[StepCallback] = None) -> None:
        """verbose=True сохраняет поведение ЛР 8 (печать шагов);
        on_step(имя_фильтра, результат) вызывается после каждого шага."""
        self._filters = list(filters)
        self._verbose = verbose
        self._on_step = on_step

    def process(self, tasks: List[Task]) -> List[Task]:
        """Применяет все фильтры по порядку, возвращает итог."""
        current = tasks
        for f in self._filters:
            current = f(current)
            if self._on_step is not None:
                self._on_step(f.__name__, current)
            if self._verbose:
                titles = []
                for task in current:
                    titles.append(task["title"])
                print(f"После '{f.__name__}':", ", ".join(titles))
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[TaskFilter]:
        return iter(self._filters)