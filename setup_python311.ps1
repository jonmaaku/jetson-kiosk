# Setup Script for Kiosk POS with Python 3.11
# 
# MediaPipe requires Python 3.9-3.11. Python 3.13 is not supported.
#
# STEP 1: Download and install Python 3.11 from:
#         https://www.python.org/downloads/release/python-3119/
#         
#         During installation, CHECK "Add Python to PATH" and use 
#         "Customize installation" to install to a custom location like:
#         C:\Python311
#
# STEP 2: Run this script after installing Python 3.11

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Kiosk POS - Environment Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check for Python 3.11
$python311 = $null

# Try common installation paths
$possiblePaths = @(
    "C:\Python311\python.exe",
    "C:\Program Files\Python311\python.exe",
    "C:\Program Files (x86)\Python311\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
)

foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        $python311 = $path
        break
    }
}

# Try py launcher
if (-not $python311) {
    try {
        $pyOutput = py -3.11 --version 2>&1
        if ($pyOutput -match "Python 3.11") {
            $python311 = "py -3.11"
        }
    } catch {}
}

if (-not $python311) {
    Write-Host "ERROR: Python 3.11 not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python 3.11 from:" -ForegroundColor Yellow
    Write-Host "  https://www.python.org/downloads/release/python-3119/" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "During installation:" -ForegroundColor Yellow
    Write-Host "  1. Check 'Add Python to PATH'" -ForegroundColor White
    Write-Host "  2. Use 'Customize installation'" -ForegroundColor White
    Write-Host "  3. Install to C:\Python311" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host "Found Python 3.11: $python311" -ForegroundColor Green
Write-Host ""

# Remove old venv if exists
if (Test-Path "venv311") {
    Write-Host "Removing old virtual environment..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "venv311"
}

# Create virtual environment
Write-Host "Creating virtual environment with Python 3.11..." -ForegroundColor Yellow
if ($python311 -eq "py -3.11") {
    py -3.11 -m venv venv311
} else {
    & $python311 -m venv venv311
}

if (-not (Test-Path "venv311\Scripts\activate.ps1")) {
    Write-Host "ERROR: Failed to create virtual environment!" -ForegroundColor Red
    exit 1
}

Write-Host "Virtual environment created!" -ForegroundColor Green
Write-Host ""

# Activate and install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
.\venv311\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "To start the server, run:" -ForegroundColor White
Write-Host "  .\venv311\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "  python server.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "Or use the start script:" -ForegroundColor White
Write-Host "  .\start_pos_py311.ps1" -ForegroundColor Cyan
Write-Host ""
