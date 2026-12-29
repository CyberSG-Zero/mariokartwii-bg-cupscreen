@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0herramientas\preparar.ps1" -Grabadora
if errorlevel 1 (pause & exit /b 1)
"%~dp0herramientas\.venv\Scripts\python.exe" "%~dp0herramientas\lote.py" %*
set R=%ERRORLEVEL%
pause
exit /b %R%
