#!/bin/bash
# URL Shortener Setup Script for Linux/Mac
# Run: bash setup.sh

echo ""
echo "======================================="
echo "URL Shortener - Setup Script"
echo "======================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 is not installed"
    echo "Install with: apt install python3 python3-pip (Ubuntu/Debian)"
    echo "             or: brew install python3 (Mac)"
    exit 1
fi

echo "[OK] Python3 detected: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "[ERROR] pip3 is not installed"
    exit 1
fi

echo "[OK] pip3 detected"

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "[WARNING] PostgreSQL not found in PATH"
    echo "Install with: apt install postgresql postgresql-contrib (Ubuntu/Debian)"
    echo "             or: brew install postgresql (Mac)"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo ""
    echo "[*] Creating virtual environment..."
    python3 -m venv venv
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "[*] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[*] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "[*] Creating .env file..."
    cp .env.example .env
    echo "[OK] .env file created - PLEASE EDIT WITH YOUR DATABASE CREDENTIALS"
    echo ""
    echo "[IMPORTANT] Edit .env with your PostgreSQL credentials:"
    echo "  - DB_HOST (usually: localhost)"
    echo "  - DB_PORT (usually: 5432)"
    echo "  - DB_NAME (usually: url_shortener)"
    echo "  - DB_USER (usually: postgres)"
    echo "  - DB_PASSWORD (your PostgreSQL password)"
    echo ""
else
    echo "[OK] .env file already exists"
fi

echo ""
echo "======================================="
echo "Setup Complete!"
echo "======================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your PostgreSQL credentials"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python server.py"
echo "4. Visit: http://localhost:8000/"
echo ""
echo "Test the API with: python test_api.py"
echo ""
