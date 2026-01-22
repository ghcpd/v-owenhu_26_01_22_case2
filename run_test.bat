@echo off
setlocal enabledelayedexpansion

echo ========================================
echo Running Dependency Security Tests
echo ========================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo Warning: Virtual environment not found. Run setup.bat first.
    echo Continuing with system Python...
)
echo.

REM Create logs directory
if not exist "logs" mkdir logs

echo [Test 1/2] Running legacy version (input_backup.py)...
echo ----------------------------------------
python input_backup.py
set LEGACY_EXIT_CODE=!ERRORLEVEL!
echo.
echo Legacy version exit code: !LEGACY_EXIT_CODE!
echo.

echo [Test 2/2] Running secured version (input.py)...
echo ----------------------------------------
python input.py
set SECURED_EXIT_CODE=!ERRORLEVEL!
echo.
echo Secured version exit code: !SECURED_EXIT_CODE!
echo.

echo ========================================
echo Test Summary
echo ========================================
echo Legacy version (input_backup.py): Exit code !LEGACY_EXIT_CODE!
echo Secured version (input.py):       Exit code !SECURED_EXIT_CODE!
echo.

if !LEGACY_EXIT_CODE! equ 0 if !SECURED_EXIT_CODE! equ 0 (
    echo Both versions executed successfully
    echo Functionality preserved after security fixes
    exit /b 0
) else (
    echo One or more versions failed
    exit /b 1
)
