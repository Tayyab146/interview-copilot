@echo off
setlocal
cd /d "%~dp0"
echo Installing Interview Copilot. Please keep this window open.
echo Progress log: "%CD%\setup.log"
call prepare.cmd >setup.log 2>&1
if errorlevel 1 exit /b 1
powershell.exe -NoProfile -NonInteractive -Command "$s=New-Object -ComObject WScript.Shell; $link=$s.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Programs')) 'Interview Copilot.lnk')); $link.TargetPath=(Join-Path $pwd.Path '.venv\Scripts\pythonw.exe'); $link.WorkingDirectory=$pwd.Path; $link.Arguments='launch.py'; $link.Save()" >>setup.log 2>&1
if errorlevel 1 exit /b 1
start "" ".venv\Scripts\pythonw.exe" launch.py
exit /b %errorlevel%
