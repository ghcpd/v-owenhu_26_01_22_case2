#!/bin/bash

# Run test script for Linux/macOS
source venv/bin/activate

echo "Running input.py..."
python input.py

echo "Running input_backup.py..."
python input_backup.py