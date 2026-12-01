"""Точка входа CLI-утилиты Task Tracker."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# Настройка путей
base_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(base_dir / "src"))

from tasktracker import TaskBoard, TaskPipeline, __version__
from tasktracker.analyzers import compute_stats
from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
    create_status_filter
)

log_path = base_dir / "data" / "app.log"

def write_log(level, message):
    """Записывает сообщение в лог"""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(f"[{stamp}] [{level}] {message}\n")
    except OSError as error:
        print(f"Предупреждение: не удалось записать в журнал: {error}", file=sys.stderr)

def fail(message, code):
    """Печатает ошибку и возвращает нужный код."""
    print(f"Ошибка: {message}", file=sys.stderr)
    write_log("ERROR", message)
    return code

def validate_tasks(data):
    """Проверяет, что данные - это список словарей с правильными полями."""
    if not isinstance(data, list):
        raise ValueError("корневой элемент должен быть списком задач")

    required = {"title": str, "priority": int, "status": str, "days_left": int}

    for i, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"задача №{i} не является объектом")

        for field, field_type in required.items():
            if field not in item:
                raise ValueError(f"в задаче №{i} нет поля '{field}'")
            value = item[field]
            if isinstance(value, bool) or not isinstance(value, field_type):
                raise ValueError(f"в задаче №{i} поле '{field}' неверного типа")
    return data

def main():
    # 1. Настройка аргументов
    parser = argparse.ArgumentParser(description="Task Tracker CLI")
    parser.add_argument("-i", "--input", required=True, help="входной файл")
    parser.add_argument("-o", "--output", default="data/output.json", help="выходной файл")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="режим работы")
    parser.add_argument("-v", "--verbose", action="store_true", help="подробный вывод")
    parser.add_argument("--min-priority", type=int, default=None, help="приоритет не ниже")
    parser.add_argument("--status", type=str, default=None, help="статус задачи")
    parser.add_argument("--days-left", type=int, default=None, help="дней до дедлайна не более")

    args = parser.parse_args()

    # Записываем в лог старт
    write_log("INFO", f"Запуск Task Tracker v{__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    # 2. Чтение файла с обработкой ошибок
    try:
        if input_path.is_dir():
            raise IsADirectoryError(str(input_path))

        text = input_path.read_text(encoding="utf-8")

        if not text.strip():
            print(f"Предупреждение: файл {input_path} пустой")
            write_log("WARNING", f"Файл {input_path} пустой")
            tasks = []
        else:
            data = json.loads(text)
            tasks = validate_tasks(data)

        write_log("INFO", f"Загружен файл: {input_path} ({len(tasks)} задач)")

    except FileNotFoundError:
        return fail(f"файл не найден: {input_path}", 1)
    except IsADirectoryError:
        return fail(f"указана папка, а не файл: {input_path}", 1)
    except PermissionError:
        return fail(f"нет прав на чтение: {input_path}", 1)
    except (json.JSONDecodeError, ValueError) as err:
        return fail(f"неверный формат {input_path}: {err}", 3)
    except Exception as err:
        return fail(f"не удалось прочитать {input_path}: {err}", 1)

    # 3. Сборка фильтров
    filters = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))

    if len(filters) == 0:
        print("Предупреждение: фильтры не заданы")
        write_log("WARNING", "Фильтры не заданы, данные без изменений")

    def log_step(name, result):
        write_log("INFO", f"Применён фильтр {name}: осталось {len(result)} задач")

    # 4. Выполнение режимов
    if args.mode == "process":
        if len(filters) == 0:
            result = tasks
        else:
            pipeline = TaskPipeline(filters, verbose=args.verbose, on_step=log_step)
            result = pipeline.process(tasks)

        # Запись файла с обработкой ошибок
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Результат сохранён: {output_path} ({len(result)} задач)")
            write_log("INFO", f"Результат сохранён: {output_path} ({len(result)} задач)")
        except OSError as err:
            return fail(f"не удалось записать {output_path}: {err}", 2)

    elif args.mode == "analyze":
        board = TaskBoard(tasks)
        for f in filters:
            board(f)
            log_step(f.__name__, board.tasks)
            if args.verbose:
                print(f"  шаг {f.__name__}: осталось {len(board)} задач")
        print(board)
        print(f"Задач на доске: {len(board)}")

        history = board.history()
        if len(history) > 0:
            print("История:", ", ".join(history))
        else:
            print("История: (фильтры не применялись)")

    elif args.mode == "stats":
        board = TaskBoard(tasks)
        for f in filters:
            board(f)
            log_step(f.__name__, board.tasks)

        stats = compute_stats(board.tasks)
        print(f"Количество задач: {len(board)}")
        print(f"Диапазон приоритетов: {stats['priority_range']}")
        print(f"Диапазон дней до дедлайна: {stats['days_left_range']}")
        print(f"По статусам: {stats['by_status']}")

    write_log("INFO", "Завершение работы, код выхода 0")
    return 0

if __name__ == "__main__":
    sys.exit(main())