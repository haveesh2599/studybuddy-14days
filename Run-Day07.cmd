@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
echo Starting StudyBuddy v0.1. Keep this window open while studying.
if not exist "%PY%" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
"%PY%" -c "import streamlit, langchain_groq, langchain_ollama, dotenv, pypdf, bs4" >nul 2>&1
if errorlevel 1 (
    echo Installing the StudyBuddy packages. This can take a few minutes.
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
"%PY%" -m streamlit run app.py --server.address=127.0.0.1 --browser.serverAddress=127.0.0.1 %*
if errorlevel 1 goto failed
exit /b 0
:failed
echo StudyBuddy could not start. Check the message above.
pause
exit /b 1
