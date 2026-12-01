#!/usr/bin/env bash
# Примеры запуска Task Tracker CLI (из корня проекта)
python main.py --help
python main.py -i data/input.json -o data/output.json --mode process -v
python main.py -i data/input.json --mode process --min-priority 4 --status open
python main.py -i data/input.json --mode analyze --min-priority 4 --days-left 3
python main.py -i data/input.json --mode stats --status open