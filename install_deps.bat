@echo off
setlocal EnableDelayedExpansion

:: Switch to the script's directory
cd /d "%~dp0"

echo ==========================================
echo       Installing Dependencies
echo ==========================================
echo.

:: ---------------------------------------------------------
:: Python Detection Logic
:: ---------------------------------------------------------
set "PYTHON_CMD="

:: 1. Try 'python'
python --version >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=python"
    goto :FoundPython
)

:: 2. Try 'py' (Windows Launcher)
py --version >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=py"
    goto :FoundPython
)

:: 3. Try 'python3'
python3 --version >nul 2>&1
if !errorlevel! equ 0 (
    set "PYTHON_CMD=python3"
    goto :FoundPython
)

:: 4. Try common installation paths (User Scope)
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%D\python.exe" (
        set "PYTHON_CMD=%%D\python.exe"
        goto :FoundPython
    )
)

:: 5. Try common installation paths (System Scope)
for /d %%D in ("C:\Python3*") do (
    if exist "%%D\python.exe" (
        set "PYTHON_CMD=%%D\python.exe"
        goto :FoundPython
    )
)

:: If we get here, Python was not found
echo [FATAL ERROR] Python was not found on your system.
echo.
echo Please install Python from https://www.python.org/downloads/
echo IMPORTANT: Check "Add Python to PATH" during installation.
echo.
pause
exit /b 1

:FoundPython
echo [INFO] Using Python: !PYTHON_CMD!
!PYTHON_CMD! --version
echo.

:: ---------------------------------------------------------
:: Install Logic
:: ---------------------------------------------------------

echo Upgrading pip...
!PYTHON_CMD! -m pip install --upgrade pip

echo.
echo Installing requirements from requirements.txt...
!PYTHON_CMD! -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b %errorlevel%
)

echo.
echo [SUCCESS] Dependencies installed successfully.
pause
