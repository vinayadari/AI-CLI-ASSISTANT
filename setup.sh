#!/bin/bash
# Quick Setup Script for AI CLI Assistant

echo "🚀 Setting up AI CLI Assistant..."

# Step 1: Check if Python is installed
echo ""
echo "📌 Step 1: Checking Python installation..."
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null
then
    echo "❌ Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi
echo "✅ Python found"

# Step 2: Check if Ollama is installed
echo ""
echo "📌 Step 2: Checking Ollama installation..."
if ! command -v ollama &> /dev/null
then
    echo "⚠️  Ollama is not installed."
    echo "Please install Ollama from: https://ollama.ai"
    echo ""
    echo "After installing, run: ollama pull llama3"
    exit 1
fi
echo "✅ Ollama found"

# Step 3: Check if llama3 model is available
echo ""
echo "📌 Step 3: Checking for llama3 model..."
if ! ollama list | grep -q "llama3"
then
    echo "⚠️  llama3 model not found."
    echo "Pulling llama3 model... (this may take a few minutes)"
    ollama pull llama3
fi
echo "✅ llama3 model ready"

# Step 4: Create virtual environment (optional but recommended)
echo ""
echo "📌 Step 4: Creating virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Step 5: Activate virtual environment
echo ""
echo "📌 Step 5: Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi
echo "✅ Virtual environment activated"

# Step 6: Install dependencies
echo ""
echo "📌 Step 6: Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"

# Step 7: Ready to run
echo ""
echo "✨ Setup complete! ✨"
echo ""
echo "To start the AI CLI Assistant, run:"
echo "  python main.py"
echo ""
echo "For help, type 'help' inside the assistant."
