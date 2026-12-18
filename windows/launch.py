"""Surface startup failures even when running with pythonw."""
import ctypes
import os
from pathlib import Path
import runpy
import traceback

home = Path(__file__).resolve().parent
os.chdir(home)
try:
    runpy.run_path(str(home / 'app.py'), run_name='__main__')
except Exception:
    log = home / 'startup.log'
    error = traceback.format_exc()
    try:
        log.write_text(error, encoding='utf-8')
    except OSError:
        pass
    ctypes.windll.user32.MessageBoxW(None, f'{error.splitlines()[-1]}\n\nStartup log: {log}',
                                   'Interview Copilot could not open', 0x10)
    raise
