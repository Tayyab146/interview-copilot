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
    for candidate in python3.13 python3.12 /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 python3; do
        if check_python "$candidate"; then
            if "$candidate" -m venv .venv-mac; then
                rm -f .venv-mac/installed.txt
                break
            fi
        fi
    done
fi
if ! check_python "$py"; then
    python3 desktop/bootstrap.py
fi
if ! cmp -s requirements.txt .venv-mac/installed.txt; then
    "$py" -m pip install -r requirements.txt
    cp requirements.txt .venv-mac/installed.txt
fi
"$py" desktop/app.py
