@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo   Sborka Geodeziia Calculator .EXE for Windows
echo ========================================================

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please install Python from python.org
    pause
    exit /b
)

echo [1/5] Creating temporary virtual environment...
python -m venv win_build_venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b
)

echo [2/5] Installing dependencies (PyQt6, PyInstaller)...
win_build_venv\Scripts\pip install PyQt6 pyinstaller
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b
)

echo [3/5] Building the standalone .EXE file...
win_build_venv\Scripts\pyinstaller --onefile --windowed --name geodesy_calc geodesy_calc.py
if %errorlevel% neq 0 (
    echo [ERROR] Build failed.
    pause
    exit /b
)

echo [4/5] Cleaning up temporary build files...
rd /s /q build
rd /s /q win_build_venv
del /q geodesy_calc.spec

echo [5/5] Success!
echo ========================================================
echo Your .EXE file is ready in the "dist" folder.
echo You can now close this window.
echo ========================================================
pause
