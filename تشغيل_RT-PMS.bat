@echo off
setlocal
cd /d "%~dp0"
title RT-PMS Local Launcher

echo ==========================================
echo RT-PMS - Local Patient Monitoring System
echo ==========================================
echo.

set "PYTHON="
where py >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=py -3"
) else (
    where python >nul 2>nul
    if not errorlevel 1 set "PYTHON=python"
)

if not defined PYTHON (
    echo Python was not found.
    echo Install Python 3.10 or newer, then run this file again.
    echo Make sure Python is added to PATH during installation.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto error
)

".venv\Scripts\python.exe" -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 goto version_error

echo Installing/checking required packages...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto error

echo.
echo Starting RT-PMS on this computer...
".venv\Scripts\python.exe" run_local.py
if errorlevel 1 goto error
goto end

:version_error
echo.
echo Python 3.10 or newer is required.
pause
exit /b 1

:error
echo.
echo An error occurred while preparing or starting RT-PMS.
echo Check Python 3.10+ and your internet connection on first run.
pause
exit /b 1

:end
endlocal
