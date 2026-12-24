@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
"%PY%" -c "import langchain_groq, langchain_ollama, dotenv" >nul 2>&1
if errorlevel 1 (
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
"%PY%" day04.py %*
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Check the message above before retrying.
pause
exit /b 1
