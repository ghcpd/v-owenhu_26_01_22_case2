# Dependency Security Audit and Fixes ✅

## Overview
This repository contains a small Python project (`input.py`) that was audited and updated to address dependency-related security issues. The following artifacts were produced:

- `input_backup.py` — original, unmodified source (backup)
- `input.py` — secured and updated source
- `requirements.txt` — explicit pinned dependency versions
- `Dockerfile` — containerized environment to run the automated tests
- `setup.sh` — Linux/macOS environment setup (creates a venv and installs requirements)
- `run_test.sh` / `run_test.bat` — OS-specific scripts that run both legacy and secured code and write structured logs to `logs/test_run.log`
- `auto_test.py` — automatic environment detection, setup, execution of tests, static checks, and log generation
- `report.json` — detailed explanation of each dependency issue and remediation
- `logs/test_run.log` — created by test runs (created after running tests)

---

## Summary of Identified Dependency Security Risks

1. requests: No timeout or URL validation — risk of hang and SSRF. (Severity: Medium) ✅ Mitigation: enforce HTTPS only and add timeouts + error handling.
2. rsa: Usage of `rsa` (legacy) for signature verification — unmaintained/less safe than `cryptography`. (Severity: High) ✅ Mitigation: replaced with `cryptography`-based verification (PKCS#1 v1.5 + SHA-256).
3. PyJWT: Token verification needed hardening (exp handling, algorithm restrictions). (Severity: Medium) ✅ Mitigation: explicitly restrict algorithm, always verify signature, enforce `exp` if present.
4. bleach: Sanitization should use safer defaults. (Severity: Low) ✅ Mitigation: use `strip=True` and pin to maintained version.
5. python-dateutil: Use strict ISO parse when possible and guard the fallback. (Severity: Low) ✅ Mitigation: prefer `datetime.fromisoformat()`, fallback to `dateutil.parser.parse` only inside a guarded block.

See `report.json` for a full, per-dependency breakdown of severity, locations, and rationale.

---

## Setup Instructions

Linux / macOS:

1. Make the script executable: `chmod +x setup.sh run_test.sh`
2. Run `./setup.sh` to create `.venv_test` and install pinned dependencies.

Windows (PowerShell / cmd):

1. Run `run_test.bat` (it will create `.venv_test` and install pinned dependencies).

Docker:

1. Build: `docker build -t metadata-crawler-test .`
2. Run: `docker run --rm metadata-crawler-test`

---

## How to Run Tests

- To run tests and generate logs on Linux/macOS: `./run_test.sh`.
- To run tests on Windows: `run_test.bat`.
- To run the automation that detects OS and runs tests (and performs static checks): `python auto_test.py`.

All test runs append structured logs to `logs/test_run.log`. Each log entry contains a timestamp, file name, command, output, and exit code. Each run also includes a final `TEST PASSED` or `TEST FAILED` status.

---

## How to interpret `logs/test_run.log`

- Logs are JSON-like chunks separated by `----`. Each chunk includes:
  - `timestamp` — UTC timestamp of the run
  - `file` — the file that was executed
  - `command` — command used to run it
  - `output` — stdout/stderr
  - `exit_code` — process exit code

- At the end of the file a line `Overall status: TEST PASSED` or `Overall status: TEST FAILED` indicates whether the automated checks considered remediation successful.

---

## Notes

- The secured `input.py` intentionally removes reliance on the legacy `rsa` package and uses `cryptography` instead. `input_backup.py` is preserved for auditing and comparison.
- The automated checks in `auto_test.py` will install the pinned dependencies into a dedicated `.venv_auto_test` venv for reproducibility.

If you want me to run the automated tests now and attach `logs/test_run.log`, say "Run auto tests" and I'll execute `auto_test.py` and report the results. 

