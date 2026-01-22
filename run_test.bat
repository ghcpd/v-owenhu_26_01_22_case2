@echo off
REM run_test.bat - Test runner for Windows
REM This script runs the automated security tests

echo Starting security tests for MetadataCrawler...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Creating...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies if needed
pip install -q -r requirements.txt

REM Set test API key
set METADATA_CRAWLER_API_KEY=test-api-key-secure

echo Running automated dependency security tests...
python auto_test.py

echo.
echo Test run complete! Check logs\test_run.log for detailed results.
pause
