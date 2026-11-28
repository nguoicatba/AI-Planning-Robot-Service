@echo off
REM [3] Mo giao dien demo robot nha hang tai http://localhost:8000 . Dong cua so nay de tat.
cd /d "%~dp0.."
if not exist .venv\Scripts\activate.bat (
  echo [LOI] Chua co .venv. Hay chay scripts\1_setup_venv.bat truoc.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -c "import fastapi, uvicorn" 2>nul || pip install fastapi uvicorn
python web\server.py
pause
