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
REM .bat cu (da co ban moi trong scripts\), demo Streamlit cu, Barman (da bo khoi de tai),
REM tai lieu hoc cu. File/thu muc nao khong con thi bo qua.
for %%F in (setup_venv.bat run_all.bat demo.bat demo_rovers.bat demo_nhahang.py benchmarks\barman results\report_barman results\results_barman.csv tai_lieu_hoc\cu tai_lieu_hoc\De6_Huong_dan_lam_chu_va_danh_gia_pipeline.md tai_lieu_hoc\De6_Kien_thuc_nen_va_Papers.md) do (
  if exist "%%F" (
    git mv "%%F" "old\%%~nxF" >nul 2>&1 || move "%%F" "old\%%~nxF" >nul
    echo   %%F  -^>  old\%%~nxF
  )
)
echo Thu muc old\ nam tai: %CD%\old

echo.
echo === 2. Thay doi se duoc commit ===
git add -A
git status --short
echo.
echo (Chon n neu chi muon don file, chua muon push.)
set /p OK=Commit va push? (y/n): 
if /i not "%OK%"=="y" (
  echo Da huy. Khong commit, khong push.
  pause
  exit /b 0
)

git commit -m "Rut con 3 thuat toan BFS, A*, GBFS; cap nhat bao cao, PPT, demo web; don file cu vao old/"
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
