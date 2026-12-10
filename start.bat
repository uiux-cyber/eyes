@echo off
rem Opens his eyes and shows what he sees in your browser. Press Ctrl+C in this window to close them.
cd /d "%~dp0"
".venv\Scripts\python.exe" eyes.py --open
pause
