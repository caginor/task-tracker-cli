"""Точка входа CLI-утилиты Task Tracker."""
import argparse
import json
import sys
from pathlib import Path

# Добавляем путь к пакету, чтобы работало без установки
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from tasktracker import TaskBoard, TaskPipeline
from tasktracker.analyzers import compute_stats
from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
    create_status_filter
)

def main():
    # 1. Настраиваем аргументы командной строки
    parser = argparse.ArgumentParser(
        description="Task Tracker CLI: фильтрация и анализ задач из JSON."
    )
    parser.add_argument("-i", "--input", required=True, help="путь к входному JSON-файлу")
    parser.add_argument("-o", "--output", default="data/output.json", help="путь к выходному файлу")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="режим работы")
    parser.add_argument("-v", "--verbose", action="store_true", help="подробный вывод")

    # Специфичные аргументы
    parser.add_argument("--min-priority", type=int, default=None, help="приоритет не ниже")
    parser.add_argument("--status", type=str, default=None, help="статус задачи")
    parser.add_argument("--days-left", type=int, default=None, help="дней до дедлайна не более")

    args = parser.parse_args()

    # 2. Читаем файл
    input_path = Path(args.input)
    text = input_path.read_text(encoding="utf-8")
    tasks = json.loads(text)

    # 3. Собираем фильтры
    filters = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))

    if len(filters) == 0:
        print("Предупреждение: фильтры не заданы, данные без изменений")

    # 4. Выполняем нужный режим
    if args.mode == "process":
        # Используем конвейер
        if len(filters) == 0:
            result = tasks
        else:
            pipeline = TaskPipeline(filters, verbose=args.verbose)
            result = pipeline.process(tasks)

        # Сохраняем результат
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Результат сохранён: {args.output} ({len(result)} задач)")

    elif args.mode == "analyze":
        # Используем класс-анализатор
        board = TaskBoard(tasks)
        for f in filters:
            board(f)
            if args.verbose:
                print(f"  шаг {f.__name__}: осталось {len(board)} задач")
        print(board)
        print(f"Задач на доске: {len(board)}")

        # Выводим историю
        history = board.history()
        if len(history) > 0:
            print("История:", ", ".join(history))
        else:
            print("История: (фильтры не применялись)")

    elif args.mode == "stats":
        # Используем статистику
        board = TaskBoard(tasks)
        for f in filters:
            board(f)

        stats = compute_stats(board.tasks)
        print(f"Количество задач: {len(board)}")
        print(f"Диапазон приоритетов: {stats['priority_range']}")
        print(f"Диапазон дней до дедлайна: {stats['days_left_range']}")
        print(f"По статусам: {stats['by_status']}")

    return 0

if __name__ == "__main__":
    sys.exit(main())