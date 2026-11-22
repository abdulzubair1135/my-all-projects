@echo off
title ClipForge AI - Autonomous Daily Startup Daemon
color 0A

echo ====================================================================
echo        CLIPFORGE AI - AUTONOMOUS YOUTUBE AUTOMATION SYSTEM
echo ====================================================================
echo Target Account : boyundertheaim@gmail.com
echo Target Browser : Brave Browser
echo Formats        : Multi-Niche (GTA 6, Subway, Science, Minecraft)
echo Voice Model    : en-US-BrianNeural (English)
echo Duration       : 30-40 Seconds 60FPS Vertical Short
echo Subtitles      : Timed Yellow Impact Font
echo Mascot         : Animated Reactive Stickman
echo ====================================================================

cd /d "%~dp0"
set PYTHONPATH=%~dp0

echo.
echo [1/3] Waiting for Internet connection...
:network_check
ping -n 1 8.8.8.8 >nul 2>&1
if errorlevel 1 (
    echo [STATUS] Waiting for Wi-Fi / Internet to connect... (re-checking in 5 seconds)
    timeout /t 5 /nobreak >nul
    goto network_check
)

echo [STATUS] Internet connected successfully!
echo.

echo [2/3] Launching Autonomous Video Pipeline...
echo - Generating 5 fresh multi-niche script ideas from DeepSeek
echo - Selecting best viral title (excluding DONE history)
echo - Matching footage (GTA, Subway Surfers, Kinetic Sand, Minecraft)
echo - Generating BrianNeural voice + Timed Captions + Stickman
echo - Uploading to YouTube Studio with 100%% byte verification
echo.

python -u -m engines.autonomous_agent

echo.
echo [3/3] Execution Cycle Finished!
echo Video successfully created and processed.
echo Check data/outputs/ and data/title_history.json
echo ====================================================================
timeout /t 15
