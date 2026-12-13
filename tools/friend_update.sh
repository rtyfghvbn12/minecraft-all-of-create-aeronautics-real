#!/bin/sh
# Автообновление адреса сервера Aironaftik 3218 (macOS / Linux)
cd "$(dirname "$0")" || exit 1

if command -v python3 >/dev/null 2>&1; then
    exec python3 friend_update.py "$@"
elif command -v python >/dev/null 2>&1; then
    exec python friend_update.py "$@"
else
    echo "Python 3 не найден."
    echo "  macOS:  brew install python3   (или скачай с https://www.python.org/downloads/)"
    echo "  Ubuntu: sudo apt install python3"
    echo "  Fedora: sudo dnf install python3"
    exit 1
fi
