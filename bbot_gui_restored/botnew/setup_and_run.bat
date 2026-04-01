@echo off
echo === BBOT TUI Setup and Run ===
echo.

echo [1/3] Checking WSL...
wsl --status >nul 2>&1
if errorlevel 1 (
    echo ERROR: WSL is not installed. Please install WSL first:
    echo   wsl --install
    pause
    exit /b 1
)
echo WSL is installed.

echo [2/3] Installing bbot in WSL...
echo Creating virtual environment...
wsl python3 -m venv ~/bbot-env
echo Installing bbot...
wsl ~/bbot-env/bin/pip install bbot
if errorlevel 1 (
    echo ERROR: Failed to install bbot
    pause
    exit /b 1
)
echo bbot installed successfully.

echo [3/3] Starting BBOT TUI...
python main.py
cmd /k
