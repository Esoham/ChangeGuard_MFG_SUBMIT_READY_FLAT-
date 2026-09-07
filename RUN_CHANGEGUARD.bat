@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo ChangeGuard MFG - Windows Setup ^& Launch
echo ========================================
echo.

if not exist ".venv\Scripts\python.exe" (
  echo [1/5] Creating virtual environment...
  py -3 -m venv .venv 2>nul || python -m venv .venv
) else (
  echo [1/5] Virtual environment already exists.
)

call .venv\Scripts\activate.bat
if errorlevel 1 goto :error

echo [2/5] Installing project dependencies...
python -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :error

echo [3/5] Seeding synthetic manufacturing database...
python demo_data\seed_database.py
if errorlevel 1 goto :error

echo [4/5] Running showcase CLI check...
python -m app.cli EC-1012
if errorlevel 1 goto :error

echo [5/5] Launching ChangeGuard MFG...
echo Your browser should open at http://localhost:8501
python -m streamlit run app\ui\streamlit_app.py
exit /b 0

:error
echo.
echo Setup stopped because a command failed.
echo Copy the error shown above and send it for troubleshooting.
pause
exit /b 1
