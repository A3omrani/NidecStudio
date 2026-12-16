@echo off
cd /d "%~dp0"
set PORT=COM18
if not "%~1"=="" set PORT=%~1
python -m mpremote connect %PORT% fs cp protocol.py :protocol.py
if errorlevel 1 goto failed
python -m mpremote connect %PORT% fs cp main.py :main.py
if errorlevel 1 goto failed
python -m mpremote connect %PORT% fs cp index.html :index.html
if errorlevel 1 goto failed
python -m mpremote connect %PORT% reset
if errorlevel 1 goto failed
echo Installed. Connect to NIDEC-Test / 12345678 and open http://192.168.4.1
pause
exit /b 0
:failed
echo Installation failed. Close REPL, check COM port and try again.
pause
exit /b 1
