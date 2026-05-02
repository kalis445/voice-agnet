#!/bin/bash

# Voice Agent Startup Script

echo "========================================"
echo "      Starting Voice Agent System       "
echo "========================================"

# 1. Setup Environment
# Ensure we are in the root directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# 2. Check Backend Dependencies
echo "Running system checks..."
python3 voice-agent/backend/check_setup.py
if [ $? -ne 0 ]; then
    echo "Warning: Some setup checks failed. Attempting to continue anyway..."
fi

# 3. Start Backend
echo "Starting FastAPI Backend on port 8000..."
# Using python -m uvicorn to ensure pathing is correct
cd voice-agent && uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 4. Start Frontend
echo "Starting Vite Frontend on port 5173..."
cd frontend && npm run dev -- --port 5173 &
FRONTEND_PID=$!

echo ""
echo "----------------------------------------"
echo "Voice Agent is now running!"
echo "----------------------------------------"
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "----------------------------------------"
echo "Press Ctrl+C to terminate both servers"

# Cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT TERM
wait
