@echo off
setlocal
cd /d "%~dp0"
if /i "%~1"=="--app" (
    call Run-Day07.cmd
    exit /b
)
set "PY=.venv\Scripts\python.exe"
echo Loading StudyBuddy Day 08. The comparison normally makes five model calls.
if not exist "%PY%" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
"%PY%" -c "import pypdf, bs4, langchain_groq, langchain_ollama, dotenv" >nul 2>&1
if errorlevel 1 (
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
"%PY%" -X utf8 -u day08.py
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Check the message above before retrying.
pause
exit /b 1
