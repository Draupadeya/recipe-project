@echo off
REM Recipe Recommendation Chatbot - Windows Launcher

echo.
echo ========================================
echo  Recipe Chatbot Launcher
echo ========================================
echo.

REM Check if Ollama is installed
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Ollama is not installed or not in PATH
    echo.
    echo Please download Ollama from: https://ollama.ai
    echo After installation, make sure to add it to your PATH
    echo.
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8+ from: https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [OK] Ollama found
echo [OK] Python found
echo.

REM Check if virtual environment exists, if not create it
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

echo.
echo ========================================
echo  Checking for Ollama models
echo ========================================
echo.

REM Check if model is available (simple check)
ollama list >nul 2>nul
if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Ollama models not accessible
    echo Make sure Ollama is running: start a new terminal and run "ollama serve"
    echo.
)

echo.
echo ========================================
echo  Starting Services
echo ========================================
echo.

REM Create a new terminal window for Ollama (optional)
echo Would you like to start Ollama? (Default: Yes)
echo Press Enter to start Ollama in new window, or press N and Enter to skip
set /p start_ollama="> "

if NOT "%start_ollama%"=="N" (
    if NOT "%start_ollama%"=="n" (
        echo Starting Ollama in new window...
        start cmd /k "ollama serve"
        timeout /t 3 /nobreak
    )
)

REM Start Flask backend
echo.
echo ========================================
echo  Starting Flask Backend
echo ========================================
echo.
echo Backend will start on: http://localhost:5000
echo.

start cmd /k "python backend/app.py"

timeout /t 3 /nobreak

REM Open frontend
echo.
echo ========================================
echo  Opening Web Interface
echo ========================================
echo.

cd frontend

REM Try to start a simple HTTP server and open browser
echo Starting web server on port 8000...
echo Opening browser...

start http://localhost:8000

python -m http.server 8000

pause
