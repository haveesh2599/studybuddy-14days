@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import langchain, langchain_groq, dotenv" >nul 2>&1
if errorlevel 1 (
    echo Installing the StudyBuddy packages in .venv ...
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
cls
"%PY%" day02.py
if errorlevel 1 goto failed
echo.
echo Take a screenshot of the first reply and your favourite answer.
pause
exit /b 0
:failed
echo.
echo Setup or experiment stopped. Check the message above.
pause
exit /b 1
