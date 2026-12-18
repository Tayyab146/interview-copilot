@echo off
setlocal
call prepare.cmd
if errorlevel 1 exit /b 1
powershell.exe -NoProfile -NonInteractive -Command "$s=New-Object -ComObject WScript.Shell; $link=$s.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Programs')) 'Interview Copilot.lnk')); $link.TargetPath=(Join-Path $pwd.Path '.venv\Scripts\pythonw.exe'); $link.WorkingDirectory=$pwd.Path; $link.Arguments='app.py'; $link.Save()"
if errorlevel 1 exit /b 1
start "" ".venv\Scripts\pythonw.exe" app.py
exit /b %errorlevel%
