@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0archivos\desinstalar.ps1" %*
set R=%ERRORLEVEL%
pause
exit /b %R%
