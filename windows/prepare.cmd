@echo off
setlocal
cd /d "%~dp0"
for %%P in ("py -3.13" "py -3.12" "python") do (
  %%~P -c "import sys,tkinter;sys.exit(sys.version_info[:2] not in [(3,12),(3,13)] or sys.maxsize < 2**32)" >nul 2>&1
  if not errorlevel 1 (
    %%~P -m venv .venv
    if not errorlevel 1 goto deps
  )
)
winget install -e --id Python.Python.3.13 --source winget --scope user --architecture x64
if errorlevel 1 goto fail
"%LocalAppData%\Programs\Python\Python313\python.exe" -m venv .venv
if errorlevel 1 goto fail
:deps
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -c "import tkinter, engine, audio_inputs, responses, openai, pyaudiowpatch, faster_whisper, sherpa_onnx"
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check internet connectivity and install Python 3.13 x64 with Tk from python.org before retrying.
pause
exit /b 1
