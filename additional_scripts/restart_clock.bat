@echo off
cd /d "%~dp0"
python frixos_client.py restart
echo Clock restarting...
pause
