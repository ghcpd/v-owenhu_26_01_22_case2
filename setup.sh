#!/bin/bash

# setup.sh - Environment setup script for Linux/macOS
# This script sets up a Python virtual environment and installs dependencies

set -e

echo "Setting up MetadataCrawler secure environment..."

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies from requirements.txt
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create logs directory
echo "Creating logs directory..."
mkdir -p logs

# Set environment variable
echo "Setting API key environment variable..."
export METADATA_CRAWLER_API_KEY="test-api-key-secure"

echo ""
echo "Setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the security tests, execute:"
echo "  python auto_test.py"
echo ""
