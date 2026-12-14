@echo off
rem Install the dependencies in .venv and start ScreenBridge from source.
setlocal
cd /d "%~dp0"

set "PY=py"
where py >nul 2>nul || set "PY=python"
%PY% --version >nul 2>nul
if errorlevel 1 (
    echo Python was not found.
    echo Install Python 3.11 or later from https://www.python.org/downloads/
    echo Tick "Add python.exe to PATH" during the installation.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating the virtual environment in .venv ...
    %PY% -m venv .venv
    if errorlevel 1 goto :error
)

echo Installing dependencies ...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet -r requirements.txt
if errorlevel 1 goto :error

echo Starting ScreenBridge ...
".venv\Scripts\python.exe" main.py
exit /b %errorlevel%

:error
echo.
echo Setup failed. Read the messages above.
pause
exit /b 1
