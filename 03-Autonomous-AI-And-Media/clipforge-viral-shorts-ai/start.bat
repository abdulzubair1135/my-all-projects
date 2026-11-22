@echo off
setlocal enabledelayedexpansion

title ClipForge AI - Autonomous Clipping & Publishing Platform
echo ==============================================================================
echo                      CLIPFORGE AI LAUNCHER (WINDOWS 11)
echo          Autonomous Creator Campaign Clipping & Publishing Platform
echo ==============================================================================
echo.

:: 1. Check Python Installation
echo [1/7] Checking Python installation...
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not in PATH! Please install Python 3.10+ from python.org.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo   Found %%i

:: 2. Check / Create Virtual Environment (Optional / fallback to system python)
echo.
echo [2/7] Checking environment...
if not exist ".venv" (
    echo   Creating local virtual environment (.venv)...
    python -m venv .venv
)

if exist ".venv\Scripts\activate.bat" (
    echo   Activating virtual environment (.venv)...
    call .venv\Scripts\activate.bat
) else (
    echo   Using active Python environment.
)

:: 3. Install / Verify Dependencies
echo.
echo [3/7] Verifying dependencies...
python -m pip install -r requirements.txt --quiet --disable-pip-version-check
if %ERRORLEVEL% neq 0 (
    echo [WARNING] Some dependencies failed to install cleanly. Continuing with existing packages...
) else (
    echo   Dependencies verified.
)

:: 4. Check FFmpeg Availability
echo.
echo [4/7] Checking FFmpeg engine...
ffmpeg -version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] FFmpeg was not detected in PATH.
    echo   Please download FFmpeg and add it to your system PATH for video rendering.
    pause
    exit /b 1
)
for /f "tokens=1-3" %%i in ('ffmpeg -version ^| findstr /i "version"') do echo   Found FFmpeg: %%k

:: 5. Check Configuration
echo.
echo [5/7] Checking configuration and database...
if not exist ".env" (
    if exist ".env.example" (
        echo   Creating .env from .env.example...
        copy .env.example .env >nul
    )
)
echo   Initializing SQLite database and seeding default records...
python -m core.init_data
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Database initialization failed. Check logs in data\logs\clipforge.log.
    pause
    exit /b 1
)

:: 6. Launch Browser Dashboard in Chrome / Default Browser
echo.
echo [6/7] Preparing Dashboard URL...
set APP_URL=http://127.0.0.1:8000
echo   ClipForge Dashboard will be available at: %APP_URL%

:: 7. Start FastAPI Backend & Open Browser
echo.
echo [7/7] Starting ClipForge AI Backend Server...
start "" "%APP_URL%"
python -m uvicorn web.app:app --host 127.0.0.1 --port 8000

pause
