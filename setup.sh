#!/bin/bash
# Quick Setup Script for Shipping Fee Transparency Solution
# Run this after cloning the repository

set -e

echo "🚀 Setting up Shipping Fee Transparency Solution..."
echo ""

# Check Python version
python_version=$(python3 --version | cut -d' ' -f2)
echo "✓ Python version: $python_version"

# Install dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt -q
echo "✓ Dependencies installed"

# Run tests
echo ""
echo "🧪 Running tests..."
python -m pytest tests/test_backend.py -v --tb=short

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Start Backend:  python src/backend/api/app.py"
echo "  2. In another terminal, test API: curl http://localhost:5000/api/health"
echo "  3. Install frontend: npm install"
echo "  4. Start frontend:  npm start"
echo ""
