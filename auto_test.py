import os
import platform
import subprocess
import logging
from datetime import datetime

# Setup logging
log_file = 'logs/test_run.log'
logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s - %(message)s')

def log(message):
    logging.info(message)
    print(message)

def run_command(command, description):
    log(f"Executing: {description}")
    log(f"Command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        log(f"Output: {result.stdout}")
        if result.stderr:
            log(f"Error: {result.stderr}")
        log(f"Exit Code: {result.returncode}")
        return result.returncode == 0
    except Exception as e:
        log(f"Exception: {e}")
        return False

def setup_environment(os_type):
    if os_type == 'Windows':
        # Assume Python installed, create venv
        run_command('python -m venv venv', 'Creating virtual environment')
        run_command('venv\\Scripts\\activate && pip install -r requirements.txt', 'Installing dependencies')
    else:
        run_command('chmod +x setup.sh && ./setup.sh', 'Running setup script')

def run_tests(os_type):
    if os_type == 'Windows':
        activate = 'venv\\Scripts\\activate && '
    else:
        activate = 'source venv/bin/activate && '
    
    success1 = run_command(f'{activate} python input.py', 'Running secured input.py')
    success2 = run_command(f'{activate} python input_backup.py', 'Running backup input_backup.py')
    
    # Test passes if secured version works and backup fails due to missing insecure dependency
    return success1 and not success2

def main():
    os_type = platform.system()
    log(f"Detected OS: {os_type}")
    
    setup_environment(os_type)
    
    test_passed = run_tests(os_type)
    
    if test_passed:
        log("TEST PASSED")
    else:
        log("TEST FAILED")

if __name__ == "__main__":
    main()