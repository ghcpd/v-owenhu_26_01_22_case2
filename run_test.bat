@echo off
set LOG_DIR=logs
if not exist %LOG_DIR% mkdir %LOG_DIR%
set LOG_FILE=%LOG_DIR%\test_run.log

REM Setup virtual environment
python -m venv .venv_test
call .venv_test\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

:run_file
set FILE=%1
if "%FILE%"=="" goto :eof
for /f "tokens=*" %%t in ('powershell -Command "Get-Date -Format o"') do set TIMESTAMP=%%t
echo ---->>%LOG_FILE%
>>%LOG_FILE% echo Timestamp: %TIMESTAMP%
>>%LOG_FILE% echo File: %FILE%
>>%LOG_FILE% echo Command: python %FILE%

python %FILE% > temp_out.txt 2>&1
set EXIT_CODE=%ERRORLEVEL%
set /p OUTPUT=<temp_out.txt
>>%LOG_FILE% echo Output:
>>%LOG_FILE% type temp_out.txt
>>%LOG_FILE% echo Exit code: %EXIT_CODE%
if %EXIT_CODE%==0 (
  >>%LOG_FILE% echo TEST PASSED: %FILE%
) else (
  >>%LOG_FILE% echo TEST FAILED: %FILE%
)

del temp_out.txt

goto :eof
