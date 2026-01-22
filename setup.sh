#!/bin/bash

echo "========================================"
echo "Environment Setup Script (Linux/macOS)"
echo "========================================"
echo ""

# Check Python version
echo "[1/5] Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "[2/5] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Removing old one..."
    rm -rf venv
fi
python3 -m venv venv
echo "Virtual environment created."
echo ""

# Activate virtual environment
echo "[3/5] Activating virtual environment..."
source venv/bin/activate
echo "Virtual environment activated."
echo ""

# Install dependencies for both versions
echo "[4/5] Installing dependencies..."
echo "Installing secured dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Installing legacy dependencies (for comparison)..."
pip install -r requirements_legacy.txt
echo ""

# Create logs directory
echo "[5/5] Creating logs directory..."
mkdir -p logs
echo "Setup complete!"
echo ""

echo "========================================"
echo "Setup Summary"
echo "========================================"
echo "✓ Python version: $PYTHON_VERSION"
echo "✓ Virtual environment: venv/"
echo "✓ Dependencies installed"
echo "✓ Logs directory: logs/"
echo ""
echo "To activate the environment manually:"
echo "  source venv/bin/activate"
echo ""
echo "To run tests:"
echo "  ./run_test.sh"
echo ""
echo "To run automatic testing:"
echo "  python auto_test.py"
echo "========================================"
