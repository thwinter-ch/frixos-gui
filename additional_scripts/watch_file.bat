@echo off
cd /d "%~dp0"
echo Watching status.txt - edit that file to update the clock
echo Press Ctrl+C to stop
echo.
python watcher.py
pause
