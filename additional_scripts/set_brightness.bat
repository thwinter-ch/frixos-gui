@echo off
cd /d "%~dp0"
set /p DAY="Day brightness (0-100): "
set /p NIGHT="Night brightness (0-100): "
python frixos_client.py brightness %DAY% %NIGHT%
pause
