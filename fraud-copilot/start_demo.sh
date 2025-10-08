#!/bin/bash

# Fraud Detection Demo Startup Script
echo "🚀 Starting Fraud-Case Co-Pilot Demo"
echo "=================================="

# Check if we're in the right directory
if [ ! -f "backend/app.py" ]; then
    echo "❌ Error: Please run this script from the fraud-copilot directory"
    exit 1
fi

# Start the backend
echo "📡 Starting FastAPI backend on http://localhost:8000"
cd backend

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "🔧 Creating virtual environment..."
    python -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

# Start the server in background
echo "🚀 Starting FastAPI server..."
uvicorn app:app --reload --port 8000 &
BACKEND_PID=$!

# Wait a moment for server to start
sleep 3

# Check if server is running
if curl -s http://localhost:8000/ > /dev/null; then
    echo "✅ Backend is running at http://localhost:8000"
else
    echo "❌ Failed to start backend"
    exit 1
fi

# Go back to root directory
cd ..

# Open frontend
echo "🌐 Opening frontend..."
echo "📁 Frontend file: $(pwd)/frontend/index.html"
echo ""
echo "🎯 Demo Instructions:"
echo "1. Open the Fraud Demo tab in the frontend"
echo "2. Click 'Run Batch (200)' to process all transactions"
echo "3. Try individual transactions with IDs like T001, T002, etc."
echo "4. Download the audit log to see detailed results"
echo ""
echo "🛑 To stop the demo, press Ctrl+C"
echo ""

# Keep script running and handle cleanup
trap "echo '🛑 Stopping backend server...'; kill $BACKEND_PID; exit 0" INT

# Open frontend in default browser
if command -v open > /dev/null; then
    open frontend/index.html
elif command -v xdg-open > /dev/null; then
    xdg-open frontend/index.html
else
    echo "Please open frontend/index.html in your browser"
fi

# Wait for user to stop
wait
