@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
echo Starting StudyBuddy v0.2. Keep this window open while the model loads.
if not exist "%PY%" (
    python -m venv .venv
    if errorlevel 1 goto failed
)
"%PY%" -c "from importlib.util import find_spec; import sys; sys.exit(any(find_spec(n) is None for n in 'streamlit langchain_groq langchain_ollama dotenv langchain_chroma pypdf bs4 tokenizers onnxruntime langchain_text_splitters'.split()))"
if errorlevel 1 (
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto failed
)
if /i "%~1"=="--demo" (
    "%PY%" -u day11.py
) else (
    "%PY%" -m streamlit run app.py --server.address=127.0.0.1 --browser.serverAddress=127.0.0.1 %*
)
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check the messages above before retrying.
pause
exit /b 1
