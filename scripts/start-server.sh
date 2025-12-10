#!/bin/bash

###############################################################################
# Manual Start Script for Gesture-Controlled Kiosk POS
###############################################################################

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "Starting Gesture-Controlled Kiosk POS..."
echo "Project directory: $PROJECT_DIR"
echo ""

# Check if virtual environment exists
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source "$PROJECT_DIR/venv/bin/activate"

# Start server
echo "Starting server on http://localhost:8000"
echo ""
echo "Gesture Control:"
echo "  • Open Hand → Fist: Start/Stop scanning"
echo "  • TTS announces total when scanning stops"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd "$PROJECT_DIR"
python server.py
