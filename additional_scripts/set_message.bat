@echo off
cd /d "%~dp0"
set /p MSG="Enter message for clock: "
python frixos_client.py message "%MSG%"
pause
