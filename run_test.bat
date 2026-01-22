@echo off

REM Run test script for Windows
call venv\Scripts\activate

echo Running input.py...
python input.py

echo Running input_backup.py...
python input_backup.py