@echo off
REM ============================================================================
REM  Build the Windows version of the PAN-OS Multi-Firewall Tool.
REM  Run this ON A WINDOWS PC (PyInstaller cannot build a Windows .exe on a Mac).
REM
REM  One-time: install Python 3 from python.org (tick "Add Python to PATH").
REM  Then double-click this file, or run it from a Command Prompt in this folder.
REM
REM  Result:  dist\PAN-OS Runner\PAN-OS Runner.exe   (share the whole folder)
REM ============================================================================

cd /d "%~dp0"

echo Creating a build environment...
py -3 -m venv .venv-win || python -m venv .venv-win
if errorlevel 1 (
    echo Could not create a virtual environment. Is Python 3 installed and on PATH?
    pause
    exit /b 1
)

call .venv-win\Scripts\activate.bat

echo Installing dependencies...
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt pyinstaller ntc-templates
if errorlevel 1 (
    echo Dependency install failed.
    pause
    exit /b 1
)

echo Building the app (this takes a minute)...
pyinstaller --noconfirm --distpath dist --workpath build build_app.spec
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Done. Your app is in:  dist\PAN-OS Runner\
echo Share that whole folder. Your coworkers run "PAN-OS Runner.exe" inside it.
echo.
pause
