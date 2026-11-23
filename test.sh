#!/usr/bin/env bash
# Запуск всех тестов: ./test.sh
PYTHON="${PYTHON:-python}"
cd "$(dirname "$0")" || exit 1
PYTHONPATH=src exec "$PYTHON" -m unittest discover -s tests -v
