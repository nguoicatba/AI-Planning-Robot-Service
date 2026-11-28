@echo off
REM [5] Don file thua vao old\ roi commit + push len GitHub (origin).
cd /d "%~dp0.."
if not exist .git (
  echo [LOI] Day khong phai thu muc git.
  pause
  exit /b 1
)

echo === 1. Chuyen file thua vao old\ ===
if not exist old mkdir old
REM 4 file .bat cu da co ban moi trong scripts\ ; demo_nhahang.py la ban Streamlit cu da thay bang web\
for %%F in (setup_venv.bat run_all.bat demo.bat demo_rovers.bat demo_nhahang.py) do (
  if exist "%%F" (
    git mv "%%F" "old\%%F" >nul 2>&1 || move "%%F" "old\%%F" >nul
    echo   old\%%F
  )
)

echo.
echo === 2. Thay doi se duoc commit ===
git add -A
git status --short
echo.
set /p OK=Commit va push? (y/n): 
if /i not "%OK%"=="y" (
  echo Da huy. Khong commit, khong push.
  pause
  exit /b 0
)

git commit -m "Domain nha hang theo luoi, demo web, bao cao docx va PPT hoc thuat moi; don file cu vao old/"
if errorlevel 1 (
  echo [LOI] Commit that bai hoac khong co gi de commit.
  pause
  exit /b 1
)
git push -u origin HEAD
if errorlevel 1 (
  echo [LOI] Push that bai. Kiem tra dang nhap GitHub / quyen ghi repo.
  pause
  exit /b 1
)
echo.
echo Xong. Da push len origin.
pause
