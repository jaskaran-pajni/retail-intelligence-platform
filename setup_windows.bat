@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher ^(py^) was not found. Install Python 3.12 first.
  pause
  exit /b 1
)
py -3.12 -m venv .venv
if errorlevel 1 (
  echo Python 3.12 was not found. Install it and retry.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check your internet connection.
  pause
  exit /b 1
)
if not exist .env copy .env.example .env >nul
python -m pipeline.bootstrap
if errorlevel 1 (
  echo Database bootstrap failed.
  pause
  exit /b 1
)
echo.
echo SETUP COMPLETE! Open run_api.bat, then run_dashboard.bat.
pause
