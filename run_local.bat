@echo off
setlocal EnableDelayedExpansion

:: Switch to the script's directory
cd /d "%~dp0"

echo ==========================================
echo       Video Workflow Local Launcher
echo ==========================================
echo.
echo Current Directory: %CD%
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
echo If you have installed Python in a custom location,
echo you can edit this script and set PYTHON_CMD to your python.exe path.
pause
exit /b 1

:FoundPython
echo [INFO] Using Python: !PYTHON_CMD!
!PYTHON_CMD! --version
echo.

:: ---------------------------------------------------------
:: Main Logic
:: ---------------------------------------------------------

echo.
echo ==========================================
echo INPUT METHOD SELECTION
echo ==========================================
echo.
echo We need your novel content.
echo We will open input.md for you to paste/write it.
echo.
set "INPUT_FILE=input.md"
set "OUTPUT_FILE=output.md"

if not exist "%INPUT_FILE%" (
    echo. > "%INPUT_FILE%"
)

echo Opening %INPUT_FILE%...
echo Please paste your content into the file, SAVE it, and CLOSE the editor.
echo.
:: Using notepad to ensure we wait for closure. 
:: If you prefer another editor, you can edit input.md manually before running this script.
start /wait notepad.exe "%INPUT_FILE%"

echo.
echo Starting workflow using content from %INPUT_FILE%...
echo Output will be saved to %OUTPUT_FILE%
echo ------------------------------------------
echo.

:: Run Python directly passing the file path and output path
!PYTHON_CMD! src/main.py -m flow -i "%INPUT_FILE%" -o "%OUTPUT_FILE%"

echo.
echo ------------------------------------------
if %errorlevel% neq 0 (
    echo [ERROR] Workflow finished with error code: %errorlevel%
) else (
    echo [SUCCESS] Workflow finished successfully.
    echo Opening output file: %OUTPUT_FILE%
    start "" "%OUTPUT_FILE%"
)

echo.
echo ------------------------------------------
if %errorlevel% neq 0 (
    echo [ERROR] Workflow finished with error code: %errorlevel%
) else (
    echo [SUCCESS] Workflow finished successfully.
)

echo.
echo Press any key to exit...
pause
