@echo off
setlocal
cd /d "%~dp0"

:: Set UTF-8 codepage to avoid Windows UnicodeEncodeError with emojis/symbols
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

echo =========================================================
echo   Starting KrishiDrishti Lite...
echo   Opening in your browser: http://localhost:8501
echo =========================================================

:: Close any lingering process on port 8501 so there is no port conflict
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8501 ^| findstr LISTENING') do (
    taskkill /F /PID %%a >nul 2>&1
)

:: Activate virtual environment
call .venv\Scripts\activate.bat

:: Open browser
start "" "http://localhost:8501"

:: Launch Streamlit app
python -m streamlit run app.py --server.port=8501

pause
