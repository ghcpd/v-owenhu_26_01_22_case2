#!/usr/bin/env python3
import os
import sys
import subprocess
import platform
from datetime import datetime
import shutil
import re
import json

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")
VENV_DIR = ".venv_auto_test"

os.makedirs(LOG_DIR, exist_ok=True)


def timestamp():
    return datetime.utcnow().isoformat() + "Z"


def log_entry(file, command, output, exit_code):
    entry = {
        "timestamp": timestamp(),
        "file": file,
        "command": " ".join(command),
        "output": output,
        "exit_code": exit_code,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("----\n")
        json.dump(entry, f, indent=2)
        f.write("\n")


def run_in_venv(command):
    """Run command in created venv (creates if missing). Returns (stdout + stderr, exit_code)."""
    # ensure venv exists
    if not os.path.exists(VENV_DIR):
        subprocess.check_call([sys.executable, "-m", "venv", VENV_DIR])
    if platform.system() == "Windows":
        python_bin = os.path.join(VENV_DIR, "Scripts", "python.exe")
        pip_bin = os.path.join(VENV_DIR, "Scripts", "pip.exe")
    else:
        python_bin = os.path.join(VENV_DIR, "bin", "python")
        pip_bin = os.path.join(VENV_DIR, "bin", "pip")

    # install requirements (best-effort)
    try:
        subprocess.check_call([python_bin, "-m", "pip", "install", "--upgrade", "pip"], stdout=subprocess.DEVNULL)
        subprocess.check_call([pip_bin, "install", "-r", "requirements.txt"], stdout=subprocess.DEVNULL)
    except subprocess.CalledProcessError as e:
        # log but continue
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp()}] Warning: pip install failed: {e}\n")

    proc = subprocess.Popen([python_bin] + command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, _ = proc.communicate()
    return out, proc.returncode


def static_checks():
    """Simple static checks to confirm mitigations.

    Uses regexes to detect *real* rsa usage (imports or attribute access) rather than any
    substring matches that may appear in comments or docstrings.
    """
    results = []
    # check input.py for timeout and cryptography and no rsa imports/usage
    with open("input.py", "r", encoding="utf-8") as f:
        src = f.read()
    uses_rsa = bool(re.search(r'(^|\n)\s*(import|from)\s+rsa\b|\brsa\.', src))
    results.append({"file": "input.py", "has_timeout": "timeout" in src, "uses_cryptography": "cryptography" in src, "uses_rsa": uses_rsa})
    with open("input_backup.py", "r", encoding="utf-8") as f:
        bsrc = f.read()
    b_uses_rsa = bool(re.search(r'(^|\n)\s*(import|from)\s+rsa\b|\brsa\.', bsrc))
    results.append({"file": "input_backup.py", "has_timeout": "timeout" in bsrc, "uses_cryptography": "cryptography" in bsrc, "uses_rsa": b_uses_rsa})
    return results


def main():
    env = platform.system()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"Auto-test run starting: {timestamp()} environment={env}\n")

    # Run run_test script appropriate for platform
    if env == "Windows":
        # run the batch which sets up venv and runs tests
        try:
            out = subprocess.check_output(["cmd.exe", "/c", "run_test.bat"], stderr=subprocess.STDOUT, text=True)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(out + "\n")
        except subprocess.CalledProcessError as e:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(e.output + "\n")
    else:
        try:
            out = subprocess.check_output(["bash", "run_test.sh"], stderr=subprocess.STDOUT, text=True)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(out + "\n")
        except subprocess.CalledProcessError as e:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(e.output + "\n")

    # Run both files in venv directly and log structured entries
    for file in ["input_backup.py", "input.py"]:
        out, code = run_in_venv([file])
        log_entry(file, [sys.executable, file], out, code)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            status = "TEST PASSED" if code == 0 else "TEST FAILED"
            f.write(f"{status} for {file} (exit code {code})\n")

    # Static checks
    checks = static_checks()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("Static checks:\n")
        json.dump(checks, f, indent=2)
        f.write("\n")

    # Determine overall success: secured file must run successfully and include mitigations
    secured_ok = True
    try:
        out, code = run_in_venv(["input.py"])
        secured_ok = (code == 0)
    except Exception:
        secured_ok = False

    mitigations_ok = any(c.get("file") == "input.py" and c.get("has_timeout") and c.get("uses_cryptography") and not c.get("uses_rsa") for c in checks)

    overall_ok = secured_ok and mitigations_ok

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"Overall status: {'TEST PASSED' if overall_ok else 'TEST FAILED'}\n")

    if not overall_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
