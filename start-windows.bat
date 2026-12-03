@echo off
REM Double-click to open the PAN-OS multi-firewall tool on Windows.
REM Needs Python 3 from python.org (tick "Add Python to PATH" when installing).
cd /d "%~dp0"

set PY=python
set PYW=pythonw
where py >nul 2>nul && (set PY=py -3& set PYW=pyw -3)

%PY% -c "import netmiko, tkinter" 2>nul
if errorlevel 1 (
    echo Installing the one dependency ^(netmiko^)...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 ( pause & exit /b 1 )
)

if not exist output mkdir output
REM pythonw/pyw runs the GUI without leaving a console window open
start "" %PYW% -m panos_runner
