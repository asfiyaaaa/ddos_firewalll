@echo off
echo Starting DDoS Firewall FastAPI Server...
echo.
cd /d "%~dp0"
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
pause



