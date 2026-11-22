@echo off
title ClipForge AI - 5 Videos Auto-Generate & YouTube Upload Test
color 0E
cd /d "%~dp0"
set PYTHONPATH=%~dp0

echo ====================================================================
echo        CLIPFORGE AI - 5 VIDEOS AUTONOMOUS PUBLISHING TEST
echo ====================================================================
echo Target Count    : 5 Viral Videos
echo Channel Account : boyundertheaim@gmail.com
echo Browser         : Brave Browser
echo Voice           : en-US-BrianNeural (English)
echo Duration        : 30-40 Seconds Each
echo ====================================================================
echo.

python -m engines.batch_runner --count 5

echo.
echo ====================================================================
echo 5 Videos Processing Completed!
echo Check data/outputs/ and data/title_history.json
echo ====================================================================
pause
