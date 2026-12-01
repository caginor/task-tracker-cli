# Task Tracker CLI

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Консольная утилита для фильтрации и анализа задач из JSON-файла. Построена на коде лабораторной работы № 8 (замыкания, декораторы, классы-анализаторы).

Репозиторий: https://github.com/caginor/task-tracker-cli

## Вариант

Вариант лабораторной № 8: **Closure_2** (Система управления задачами, Task Tracker). 
Предметная область: задачи команды разработчиков. 
Тип данных: `list[dict]`.
Формат входных данных: **JSON** (название, приоритет, статус, дни до дедлайна).

## Структура проекта

```text
task-tracker-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   └── input.json
├── src/
│   └── tasktracker/
│       ├── __init__.py
│       ├── factories/    (transformers.py)
│       ├── decorators/   (tools.py)
│       ├── analyzers/    (analyzer.py)
│       └── pipeline/     (processor.py)
├── tests/
└── examples/
    └── demo_usage.sh
```

## Установка и требования

Python 3.8+, внешние зависимости не нужны.

```bash
git clone https://github.com/caginor/task-tracker-cli.git
cd task-tracker-cli
```

## Примеры запуска

```bash
python main.py --help
python main.py -i data/input.json -o data/output.json --mode process -v
python main.py -i data/input.json --mode process --min-priority 4 --status open
python main.py -i data/input.json --mode analyze --min-priority 4 --days-left 3
python main.py -i data/input.json --mode stats
```

Режим `stats` показывает: количество задач, диапазон приоритетов, диапазон дней до дедлайна, распределение по статусам.

## Формат входного файла

```json
[
  {"title": "Задача 1", "priority": 3, "status": "open", "days_left": 6}
]
```

Обязательные поля: `title` (str), `priority` (int), `status` (str), `days_left` (int).

## Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|---|
| --input | -i | str | да | — | путь к входному файлу |
| --output | -o | str | нет | data/output.json | путь к результату (режим process) |
| --mode | -m | str (process/analyze/stats) | нет | process | режим работы |
| --verbose | -v | флаг | нет | False | подробный вывод шагов |
| --min-priority | — | int | нет | None | приоритет не ниже |
| --status | — | str | нет | None | задачи с заданным статусом |
| --days-left | — | int | нет | None | до дедлайна не более N дней |

Коды выхода: 0 — успех; 1 — нет файла / папка / нет прав на чтение; 2 — нет прав на запись; 3 — битый JSON или неверная структура.

## Тесты

```bash
python -m unittest discover tests -v
```
## Отчет по лабораторной работе

### 1. Вывод тестов
![Вывод тестов](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/дымовые%20тесты.png?raw=true)

### 2. Проверка негативных сценариев
![Сценарии](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/6%20сценариев.png?raw=true)

### 3. Режимы работы (process, analyze, stats)
![Режим process](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/mode%20process.png?raw=true)
![Режим analyze](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/mode%20analyze.png?raw=true)
![Режим stats](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/mode%20stats.png?raw=true)

### 4. Справка --help
![Справка](https://github.com/caginor/task-tracker-cli/blob/main/tests_image/--help.png?raw=true)

## Автор

Шутылев Михаил Антонович, ИТ-1.
