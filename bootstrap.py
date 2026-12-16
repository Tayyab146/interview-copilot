"""Provision a compatible interpreter without changing the default Python."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

CHECK = ('import sys, tkinter; sys.exit(sys.version_info[:2] not in '
         '[(3,12),(3,13)] or sys.maxsize <= 2**32)')


def provision(env_dir):
    print('Detected Python', sys.version.split()[0],
          '— preparing separate Python 3.13 for Interview Copilot.', flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        uv = shutil.which('uv')
        if not uv:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--only-binary=:all:',
                            '--target', tmp, 'uv>=0.9,<1'], check=True)
            name = 'uv.exe' if os.name == 'nt' else 'uv'
            uv = next(p for p in Path(tmp).rglob(name) if p.is_file())
        subprocess.run([str(uv), 'venv', '--python', '3.13', '--managed-python',
                        '--seed', '--allow-existing', env_dir], check=True)
    python = Path(env_dir) / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    subprocess.run([str(python), '-c', CHECK], check=True)
    (Path(env_dir)/'installed.txt').unlink(missing_ok=True)


if __name__ == '__main__':
    try:
        provision('.venv' if os.name == 'nt' else '.venv-mac')
    except (OSError, subprocess.CalledProcessError, StopIteration):
        print('Automatic setup failed. Install 64-bit Python 3.13 with Tk from '
              'https://www.python.org/downloads/ alongside your existing Python and rerun the launcher.')
        sys.exit(1)
