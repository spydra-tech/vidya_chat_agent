#!/bin/bash

# Vidya Chat Agent Startup Script (UV Optimized)

echo "🚀 Starting Vidya Chat Agent with UV..."

# Check if UV is installed
if ! command -v uv &> /dev/null; then
    echo "❌ UV is not installed. Installing UV..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "✅ UV installed! Please restart your terminal and run this script again."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from config.example..."
    if [ -f config.example ]; then
        cp config.example .env
        echo "✅ .env file created from config.example"
        echo "📝 Please edit .env file and add your GEMINI_API_KEY"
        echo "   Then run this script again."
        exit 1
    else
        echo "❌ config.example not found. Please create .env file manually."
        exit 1
    fi
fi

# Load environment variables
echo "🔧 Loading environment variables..."
export $(cat .env | grep -v '^#' | xargs)

# Check if GEMINI_API_KEY is set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "❌ GEMINI_API_KEY not set in .env file"
    echo "📝 Please add your Gemini API key to the .env file"
    exit 1
fi

# Sync dependencies with UV
echo "📦 Syncing dependencies with UV..."
uv sync

# Run the Gemini integration test first
echo "🧪 Testing Gemini integration..."
uv run python test_gemini.py

if [ $? -ne 0 ]; then
    echo "❌ Gemini integration test failed. Please fix the issues before starting the server."
    exit 1
fi

# Run the general setup tests
echo "🧪 Running general setup tests..."
uv run python test_setup.py

if [ $? -eq 0 ]; then
    echo "✅ All tests passed! Starting the server..."
    echo "🌐 Server will be available at: http://localhost:${PORT:-8000}"
    echo "📚 API docs will be available at: http://localhost:${PORT:-8000}/docs"
    echo "🔍 Health check at: http://localhost:${PORT:-8000}/health"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""
    
    # Start the server using UV
    uv run python main.py
else
    echo "❌ General tests failed. Please fix the issues before starting the server."
    exit 1
fi
