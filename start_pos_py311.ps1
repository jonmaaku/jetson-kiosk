# Start Script for Kiosk POS (Python 3.11 environment)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Gesture-Controlled Kiosk POS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv311 exists
if (-not (Test-Path "venv311\Scripts\Activate.ps1")) {
    Write-Host "ERROR: Python 3.11 environment not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run the setup script first:" -ForegroundColor Yellow
    Write-Host "  .\setup_python311.ps1" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

# Activate virtual environment
Write-Host "Activating Python 3.11 environment..." -ForegroundColor Yellow
.\venv311\Scripts\Activate.ps1

# Check model
if (-not (Test-Path "weights\v4dataset_yolo11n_best.pt")) {
    Write-Host "WARNING: Product model not found at weights\v4dataset_yolo11n_best.pt" -ForegroundColor Yellow
}

# Start server
Write-Host ""
Write-Host "Starting Gesture-Controlled Kiosk POS..." -ForegroundColor Green
Write-Host ""
Write-Host "Access the POS system at:" -ForegroundColor White
Write-Host "  http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Gesture Control:" -ForegroundColor White
Write-Host "  Open Hand -> Fist: Start/Stop scanning" -ForegroundColor Yellow
Write-Host "  TTS announces total when scanning stops" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor White
Write-Host ""

python server.py
