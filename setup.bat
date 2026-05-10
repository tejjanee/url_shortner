@echo off
REM URL Shortener Setup Script for Windows

echo.
echo ======================================
echo URL Shortener - Setup Script
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python detected

REM Check if PostgreSQL is installed
where psql >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] PostgreSQL not found in PATH
    echo Please ensure PostgreSQL is installed and added to PATH
    echo You can test with: psql --version
)

REM Create virtual environment
if not exist venv (
    echo.
    echo [*] Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [*] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

REM Create .env file if it doesn't exist
if not exist .env (
    echo.
    echo [*] Creating .env file...
    copy .env.example .env
    echo [OK] .env file created - PLEASE EDIT WITH YOUR DATABASE CREDENTIALS
    echo.
    echo [IMPORTANT] Open .env and update these values:
    echo   - DB_PASSWORD (your PostgreSQL password)
    echo   - Other settings as needed
    echo.
) else (
    echo [OK] .env file already exists
)

echo.
echo ======================================
echo Setup Complete!
echo ======================================
echo.
echo Next steps:
echo 1. Edit .env with your PostgreSQL credentials
echo 2. Run: python server.py
echo 3. Visit: http://localhost:8000/
echo.
echo Test the API with: python test_api.py
echo.

pause
