# Quick Start Script for Gesture-Controlled Kiosk POS (Windows)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Gesture-Controlled Kiosk POS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    .\venv\Scripts\Activate.ps1
    pip install --upgrade pip
    pip install -r requirements.txt
    
    Write-Host "✓ Setup complete!" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment found" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Check if YOLO model exists
if (-not (Test-Path "weights\v4dataset_yolo11n_best.pt")) {
    Write-Host "✗ Product detection model not found at weights\v4dataset_yolo11n_best.pt" -ForegroundColor Red
    Write-Host "Please ensure the model file is in the weights\ directory" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Product model found" -ForegroundColor Green

# Start server
Write-Host ""
Write-Host "Starting Gesture-Controlled Kiosk POS..." -ForegroundColor Green
Write-Host ""
Write-Host "Access the POS system at:"
Write-Host "  → http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Gesture Control:"
Write-Host "  • Open Hand → Fist: Start/Stop scanning" -ForegroundColor Yellow
Write-Host "  • TTS announces total when scanning stops" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""

python server.py
