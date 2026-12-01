"""Декораторы для функций обработки задач."""
import functools
from typing import Any, Callable

def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Выводит в консоль имя, аргументы и результат каждого вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"Имя: '{func.__name__}'")
        print(f"Аргументы: {args}, {kwargs}")
        result = func(*args, **kwargs)
        print(f"Результат: {result}")
        return result
    return wrapper

def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции; счётчик доступен как атрибут call_count."""
    call_count = 0

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        nonlocal call_count
        call_count += 1
        wrapper.call_count = call_count
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Повторяет вызов до times раз; при неудаче пробрасывает последнее исключение."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
            raise last_exception
        return wrapper
    return decorator