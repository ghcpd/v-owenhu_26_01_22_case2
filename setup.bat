@echo off
setlocal

echo ========================================
echo Environment Setup Script (Windows)
echo ========================================
echo.

REM Check Python version
echo [1/5] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher.
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python %PYTHON_VERSION%
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists. Removing old one...
    rmdir /s /q venv
)
python -m venv venv
echo Virtual environment created.
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated.
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
echo Installing secured dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Installing legacy dependencies (for comparison)...
pip install -r requirements_legacy.txt
echo.

REM Create logs directory
echo [5/5] Creating logs directory...
if not exist "logs" mkdir logs
echo Setup complete!
echo.

echo ========================================
echo Setup Summary
echo ========================================
echo Python version: %PYTHON_VERSION%
echo Virtual environment: venv\
echo Dependencies installed
echo Logs directory: logs\
echo.
echo To activate the environment manually:
echo   venv\Scripts\activate.bat
echo.
echo To run tests:
echo   run_test.bat
echo.
echo To run automatic testing:
echo   python auto_test.py
echo ========================================

endlocal
