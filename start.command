#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
trap 'echo "Startup failed. Check the message above and the macOS section in README.md."; read -r -p "Press Return to close." || true' ERR
check_python() {
    "$1" -c 'import sys, tkinter; sys.exit(sys.version_info[:2] not in [(3,12),(3,13)])' >/dev/null 2>&1
}
py=.venv-mac/bin/python
if ! check_python "$py"; then
    for candidate in python3.13 python3.12 python3; do
        if check_python "$candidate"; then
            "$candidate" -m venv .venv-mac
            break
        fi
    done
fi
if ! check_python "$py"; then
    echo 'Install Python 3.12 or 3.13 with Tk from https://www.python.org/downloads/macos/ and try again.'
    exit 1
fi
if ! cmp -s requirements.txt .venv-mac/installed.txt; then
    "$py" -m pip install -r requirements.txt
    cp requirements.txt .venv-mac/installed.txt
fi
"$py" app.py
