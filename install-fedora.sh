#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Не найден Python 3. Установи его командой: dnf install python3 (нужны права администратора)"
  exit 1
fi
chmod +x run.sh server.py
echo "Установка завершена. Дополнительные библиотеки не нужны."
echo "Для запуска выполни: ./run.sh"
