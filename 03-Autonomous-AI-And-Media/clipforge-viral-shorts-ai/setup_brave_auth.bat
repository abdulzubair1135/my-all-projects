@echo off
title ClipForge AI - Brave YouTube Studio Login Setup
color 0B
cd /d "%~dp0"
set PYTHONPATH=%~dp0
echo ====================================================================
echo ClipForge AI - One-Time Brave YouTube Studio Authentication
echo Account: boyundertheaim@gmail.com
echo ====================================================================
python integrations\setup_brave_auth.py
pause
