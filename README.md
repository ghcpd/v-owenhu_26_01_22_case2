# Dependency Security Audit and Fix for input.py

## Overview

This project contains the original `input.py` file, a backup `input_backup.py`, and various scripts for setting up and testing the environment. The main purpose is to demonstrate dependency security fixes, particularly replacing the vulnerable `rsa` library with the secure `cryptography` library.

## Generated Files

- `input.py`: The secured version of the source code.
- `input_backup.py`: Backup of the original vulnerable code.
- `requirements.txt`: List of dependencies with secure versions.
- `Dockerfile`: For containerized environment setup.
- `setup.sh`: Setup script for Linux/macOS.
- `run_test.sh`: Test runner for Linux/macOS.
- `run_test.bat`: Test runner for Windows.
- `auto_test.py`: Automatic test script that detects environment and runs tests.
- `logs/test_run.log`: Log file containing test outputs.

## Identified Dependency Security Risks

1. **Use of deprecated and vulnerable `rsa` library**:
   - **Severity**: High
   - **Affected Dependency**: rsa (unmaintained)
   - **Affected Code**: `input.py`, lines 3 and 17-22 (verify_payload method)
   - **Risk**: The rsa library is deprecated and has known vulnerabilities, including timing attacks that could allow signature forgery.
   - **Mitigation**: Replaced with `cryptography` library, which is actively maintained and secure.

## Setup Instructions

### Using Docker
1. Build the image: `docker build -t metadata-crawler .`
2. Run the container: `docker run metadata-crawler`

### On Linux/macOS
1. Run `./setup.sh` to set up the virtual environment and install dependencies.
2. Run `./run_test.sh` to test both versions.

### On Windows
1. Run `run_test.bat` to test both versions (assumes Python and pip are installed).

## Running Tests

### Manual Testing
- Use `run_test.sh` on Linux/macOS or `run_test.bat` on Windows.

### Automatic Testing
- Run `python auto_test.py` to automatically detect the environment, set up, and run tests for both `input.py` and `input_backup.py`.

## Inspecting Logs

- Check `logs/test_run.log` for detailed output.
- Each test run includes timestamp, command, output, and exit code.
- Final status: "TEST PASSED" if both runs succeed, "TEST FAILED" otherwise.
- Success indicates that the secured version works without breaking functionality, while the backup may fail due to missing dependencies.