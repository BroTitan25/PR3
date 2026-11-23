#!/usr/bin/env bash
# Запуск: ./run.sh -i examples/web_server.conf -o out.xml
PYTHON="${PYTHON:-python}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
exec "$PYTHON" "$ROOT/src" "$@"
