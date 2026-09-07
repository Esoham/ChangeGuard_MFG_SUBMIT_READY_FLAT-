@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run RUN_CHANGEGUARD.bat once first to create the environment.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python scripts\verify_submission.py
pause
