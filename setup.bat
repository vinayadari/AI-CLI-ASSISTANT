@echo off
REM Quick Setup Script for AI CLI Assistant (Windows)

echo ========================================
echo   AI CLI Assistant - Quick Setup
echo ========================================
echo.

REM Step 1: Check Python
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.8 or higher from https://www.python.org
    pause
    exit /b 1
)
echo [OK] Python found
echo.

REM Step 2: Check Ollama
echo [2/6] Checking Ollama installation...
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Ollama is not installed!
    echo Please install Ollama from: https://ollama.ai
    echo After installing, run: ollama pull llama3
    pause
    exit /b 1
)
echo [OK] Ollama found
echo.

REM Step 3: Check llama3 model
echo [3/6] Checking for llama3 model...
ollama list | findstr "llama3" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] llama3 model not found. Pulling it now...
    ollama pull llama3
)
echo [OK] llama3 model ready
echo.

REM Step 4: Create virtual environment
echo [4/6] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)
echo.

REM Step 5: Activate and install dependencies
echo [5/6] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo [OK] Dependencies installed
echo.

REM Step 6: Done
echo [6/6] Setup complete!
echo.
echo ========================================
echo   Ready to use!
echo ========================================
echo.
echo To start the AI CLI Assistant, run:
echo   python main.py
echo.
echo For help, type 'help' inside the assistant.
echo.
pause
