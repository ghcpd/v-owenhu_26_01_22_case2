#!/usr/bin/env bash
set -euo pipefail

LOG_DIR=logs
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/test_run.log"

# Ensure environment
./setup.sh

run_and_log() {
    TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    FILE=$1
    CMD=("python" "$FILE")

    echo "----" | tee -a "$LOG_FILE"
    echo "Timestamp: $TIMESTAMP" | tee -a "$LOG_FILE"
    echo "File: $FILE" | tee -a "$LOG_FILE"
    echo "Command: ${CMD[*]}" | tee -a "$LOG_FILE"

    OUTPUT=$("${CMD[@]}" 2>&1) || EXIT_CODE=$?; EXIT_CODE=${EXIT_CODE:-0}
    echo "Output:\n$OUTPUT" | tee -a "$LOG_FILE"
    echo "Exit code: $EXIT_CODE" | tee -a "$LOG_FILE"

    if [ "$EXIT_CODE" -eq 0 ]; then
        echo "TEST PASSED: $FILE" | tee -a "$LOG_FILE"
    else
        echo "TEST FAILED: $FILE" | tee -a "$LOG_FILE"
    fi
}

# Run backup (legacy) and secured versions
run_and_log "input_backup.py"
run_and_log "input.py"

echo "Run complete. Logs saved to $LOG_FILE"
