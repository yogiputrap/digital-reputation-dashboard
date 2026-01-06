#!/bin/bash
# DIGIRE Run Script - Start the backend server

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Virtual environment not found. Run ./setup.sh first"
    exit 1
fi

echo "🚀 Starting DIGIRE Backend..."
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

python -m uvicorn app.main:app --reload --port 8000
