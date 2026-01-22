#!/bin/bash

# run_test.sh - Test runner for Linux/macOS
# This script runs the automated security tests

set -e

echo "Starting security tests for MetadataCrawler..."
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Virtual environment not activated. Activating..."
    source venv/bin/activate
fi

# Set test API key
export METADATA_CRAWLER_API_KEY="test-api-key-secure"

echo "Running automated dependency security tests..."
python auto_test.py

echo ""
echo "Test run complete! Check logs/test_run.log for detailed results."
