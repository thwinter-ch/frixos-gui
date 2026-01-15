@echo off
cd /d "%~dp0"
echo Starting Frixos Dashboard...
start http://localhost:5000
python dashboard.py
