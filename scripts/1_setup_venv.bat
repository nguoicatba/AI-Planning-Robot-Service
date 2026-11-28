@echo off
REM [1] Tao venv va cai thu vien (Windows). Chay 1 lan: double-click hoac go scripts\1_setup_venv.bat
cd /d "%~dp0.."
python -m venv .venv
if errorlevel 1 (
  echo [LOI] Khong tao duoc venv. Kiem tra Python 3.10+ da cai va co trong PATH.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo === Kiem tra nhanh ===
python -m pytest -q
echo.
echo Xong. Lan sau mo terminal tai thu muc nay va go:  .venv\Scripts\activate
pause
