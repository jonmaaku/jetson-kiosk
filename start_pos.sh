#!/bin/bash
# Quick Start Script for Gesture-Controlled Kiosk POS

echo "========================================"
echo "  Gesture-Controlled Kiosk POS"
echo "========================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    
    echo -e "${YELLOW}Installing dependencies...${NC}"
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    echo -e "${GREEN}✓ Setup complete!${NC}"
else
    echo -e "${GREEN}✓ Virtual environment found${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Check if YOLO model exists
if [ ! -f "weights/v4dataset_yolo11n_best.pt" ]; then
    echo -e "${RED}✗ Product detection model not found at weights/v4dataset_yolo11n_best.pt${NC}"
    echo -e "${YELLOW}Please ensure the model file is in the weights/ directory${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Product model found${NC}"

# Start server
echo ""
echo -e "${GREEN}Starting Gesture-Controlled Kiosk POS...${NC}"
echo ""
echo "Access the POS system at:"
echo "  → http://localhost:8000"
echo ""
echo "Gesture Control:"
echo "  • Open Hand → Fist: Start/Stop scanning"
echo "  • TTS announces total when scanning stops"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 server.py
