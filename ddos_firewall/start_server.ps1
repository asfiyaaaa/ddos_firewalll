# Start DDoS Firewall FastAPI Server
Write-Host "Starting DDoS Firewall FastAPI Server..." -ForegroundColor Green
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Start the server
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload



