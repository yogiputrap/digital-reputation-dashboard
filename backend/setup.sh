#!/bin/bash
# DIGIRE Setup Script - Automatic installation and startup

echo "=============================================="
echo "🚀 DIGIRE - Digital Reputation Dashboard Setup"
echo "=============================================="

# Check Python version
PYTHON_CMD=""
if command -v python3.12 &> /dev/null; then
    PYTHON_CMD="python3.12"
elif command -v python3.11 &> /dev/null; then
    PYTHON_CMD="python3.11"
elif command -v python3.10 &> /dev/null; then
    PYTHON_CMD="python3.10"
elif command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    echo "❌ Python 3 not found. Please install Python 3.10, 3.11, or 3.12"
    exit 1
fi

echo "📦 Using Python: $PYTHON_CMD"
$PYTHON_CMD --version

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    $PYTHON_CMD -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📥 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install fastapi uvicorn[standard] sqlalchemy python-dotenv pydantic pydantic-settings httpx beautifulsoup4 lxml

# Install Playwright (optional, for scraper mode)
echo "🎭 Installing Playwright..."
pip install playwright
python -m playwright install chromium || echo "⚠️ Playwright browser install failed (optional)"

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
fi

echo ""
echo "=============================================="
echo "✅ Setup complete!"
echo "=============================================="
echo ""
echo "To start the server, run:"
echo "  source venv/bin/activate"
echo "  python -m uvicorn app.main:app --reload --port 8000"
echo ""
echo "Or simply run: ./run.sh"
