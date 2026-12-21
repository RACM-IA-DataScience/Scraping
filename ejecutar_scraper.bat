@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" scraper-python.py >> "%~dp0scraper.log" 2>&1
) else (
    python scraper-python.py >> "%~dp0scraper.log" 2>&1
)