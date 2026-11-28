@echo off
REM [4] Demo benchmark Rovers (IPC 2023) tai http://localhost:8502. Dong cua so nay de tat.
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
start "" cmd /c "timeout /t 5 >nul & start http://localhost:8502"
streamlit run demo_app.py --server.port 8502 --server.headless true --browser.gatherUsageStats false
pause
