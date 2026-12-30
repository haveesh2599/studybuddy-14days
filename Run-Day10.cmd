@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
echo Loading StudyBuddy Day 10. Please wait while Python starts.
if not exist "%PY%" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
"%PY%" -c "import langchain_chroma, onnxruntime, tokenizers, langchain_text_splitters, pypdf, bs4, numpy, httpx" >nul 2>&1
if errorlevel 1 (
    echo Installing the project packages. This may take several minutes.
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
"%PY%" -X utf8 -u day10.py %*
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Check the message above before retrying.
pause
exit /b 1
