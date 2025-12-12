#!/bin/bash

echo "Setting up Fitbit Conversational AI POC..."

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env file. Please add your ANTHROPIC_API_KEY."
fi

if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required but not installed."
    exit 1
fi

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your ANTHROPIC_API_KEY"
echo "2. Run: jupyter notebook demo.ipynb"
echo "   OR"
echo "   Run: python cli.py"
echo ""


