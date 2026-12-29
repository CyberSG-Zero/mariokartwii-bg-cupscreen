@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0herramientas\preparar.ps1"
if errorlevel 1 (pause & exit /b 1)
"%~dp0herramientas\.venv\Scripts\python.exe" "%~dp0herramientas\convertir.py" %*
set R=%ERRORLEVEL%
pause
exit /b %R%
