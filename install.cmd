@echo off
rem Double-click to set up ForgeAI: finds a system Python 3.11+, creates .venv here and installs dependencies.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1" -NoTests
echo.
if errorlevel 1 (echo Setup failed. See the message above.) else (echo Setup finished. Start with: scripts\forgeai.cmd chat)
pause
