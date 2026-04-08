#!/bin/bash

# Recipe Recommendation Chatbot - macOS/Linux Launcher

echo ""
echo "========================================"
echo "  Recipe Chatbot Launcher"
echo "========================================"
echo ""

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "[ERROR] Ollama is not installed"
    echo ""
    echo "Please download Ollama from: https://ollama.ai"
    echo ""
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo ""
    echo "Please install Python 3.8+ from: https://python.org"
    echo ""
    exit 1
fi

echo "[OK] Ollama found"
echo "[OK] Python found"
echo ""

# Create virtual environment if needed
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

echo ""
echo "========================================"
echo "  Starting Services"
echo "========================================"
echo ""

# Check if Ollama server is running
if ! nc -z localhost 11434 2>/dev/null; then
    echo "[WARNING] Ollama doesn't appear to be running"
    echo ""
    echo "Open a new terminal and run:"
    echo "  ollama serve"
    echo ""
    read -p "Press Enter once you've started Ollama..."
fi

# Start Flask backend in background
echo ""
echo "========================================"
echo "  Starting Flask Backend"
echo "========================================"
echo ""
echo "Backend will start on: http://localhost:5000"
echo ""

python backend/app.py &
BACKEND_PID=$!

sleep 2

# Start frontend web server and open browser
echo ""
echo "========================================"
echo "  Opening Web Interface"
echo "========================================"
echo ""

cd frontend
echo "Starting web server on port 8000..."

python3 -m http.server 8000 > /dev/null 2>&1 &
WEB_PID=$!

sleep 1

# Try to open browser
if command -v open &> /dev/null; then
    open http://localhost:8000
elif command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8000
else
    echo "Open your browser to: http://localhost:8000"
fi

echo ""
echo "Services running:"
echo "  - Web UI: http://localhost:8000"
echo "  - API Backend: http://localhost:5000"
echo "  - Ollama: http://localhost:11434"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for background processes
wait $BACKEND_PID $WEB_PID
