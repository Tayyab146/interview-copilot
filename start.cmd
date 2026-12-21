@echo off
setlocal
cd /d "%~dp0"
set "VENV_PY=.venv\Scripts\python.exe"
if exist "%VENV_PY%" (
    "%VENV_PY%" -c "import sys, tkinter; assert sys.version_info[:2] in [(3,12),(3,13)]" >nul 2>&1
    if not errorlevel 1 goto install
)
for %%P in ("python" "py -3.13" "py -3.12") do (
    %%~P -c "import sys, tkinter; assert sys.version_info[:2] in [(3,12),(3,13)] and sys.maxsize > 2**32" >nul 2>&1
    if not errorlevel 1 (
        %%~P -m venv .venv
        if not errorlevel 1 goto install
    )
)
for %%P in ("python" "py -3") do (
    %%~P -c "import sys; sys.exit(sys.version_info.major != 3)" >nul 2>&1
    if not errorlevel 1 (
        %%~P desktop\bootstrap.py
        if errorlevel 1 goto fail
        goto install
    )
)
echo Install Python 3.13 x64 with Tk from python.org.
goto fail
:install
"%VENV_PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
"%VENV_PY%" desktop\app.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Review the error above.
pause
exit /b 1
