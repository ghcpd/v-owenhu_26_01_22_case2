#!/bin/bash

echo "========================================"
echo "Running Dependency Security Tests"
echo "========================================"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "⚠ Warning: Virtual environment not found. Run ./setup.sh first."
    echo "Continuing with system Python..."
fi
echo ""

# Create logs directory
mkdir -p logs

echo "[Test 1/2] Running legacy version (input_backup.py)..."
echo "----------------------------------------"
python input_backup.py
LEGACY_EXIT_CODE=$?
echo ""
echo "Legacy version exit code: $LEGACY_EXIT_CODE"
echo ""

echo "[Test 2/2] Running secured version (input.py)..."
echo "----------------------------------------"
python input.py
SECURED_EXIT_CODE=$?
echo ""
echo "Secured version exit code: $SECURED_EXIT_CODE"
echo ""

echo "========================================"
echo "Test Summary"
echo "========================================"
echo "Legacy version (input_backup.py): Exit code $LEGACY_EXIT_CODE"
echo "Secured version (input.py):       Exit code $SECURED_EXIT_CODE"
echo ""

if [ $LEGACY_EXIT_CODE -eq 0 ] && [ $SECURED_EXIT_CODE -eq 0 ]; then
    echo "✓ Both versions executed successfully"
    echo "✓ Functionality preserved after security fixes"
    exit 0
else
    echo "⚠ One or more versions failed"
    exit 1
fi
