"""Фабрики-замыкания для создания параметризованных фильтров задач."""
from typing import Any, Callable, Dict, List

Task = Dict[str, Any]
TaskFilter = Callable[[List[Task]], List[Task]]

def create_priority_filter(min_priority: int) -> TaskFilter:
    """Возвращает фильтр, оставляющий задачи с приоритетом не ниже min_priority."""
    def filter_func(tasks: List[Task]) -> List[Task]:
        result = []
        for task in tasks:
            if task["priority"] >= min_priority:
                result.append(task)
        return result
    filter_func.__name__ = f"priority_filter({min_priority})"
    return filter_func

def create_status_filter(status: str) -> TaskFilter:
    """Возвращает фильтр, оставляющий задачи с заданным статусом."""
    def filter_func(tasks: List[Task]) -> List[Task]:
        result = []
        for task in tasks:
            if task["status"] == status:
                result.append(task)
        return result
    filter_func.__name__ = f"status_filter({status})"
    return filter_func

def create_deadline_filter(days_left: int) -> TaskFilter:
    """Возвращает фильтр задач, до дедлайна которых осталось не более days_left дней."""
    def filter_func(tasks: List[Task]) -> List[Task]:
        result = []
        for task in tasks:
            if task["days_left"] <= days_left:
                result.append(task)
        return result
    filter_func.__name__ = f"deadline_filter({days_left})"
    return filter_func

def create_pipeline(filters: List[TaskFilter]) -> TaskFilter:
    """Возвращает функцию, применяющую фильтры последовательно (слева направо)."""
    def pipeline(tasks: List[Task]) -> List[Task]:
        current = tasks
        for f in filters:
            current = f(current)
        return current
    pipeline.__name__ = "pipeline"
    return pipeline