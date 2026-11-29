@echo off
REM [2] Chay toan bo thuc nghiem + xuat bao cao (Windows)
REM Fast Downward (baseline): cai san qua requirements.txt (up-fast-downward), runner tu do -> KHONG can Docker.
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
REM Domain tu thiet ke: robot nha hang
python eval\runner.py --bench nhahang --timeout 300 --reps 3 --out results\results_nhahang.csv
python eval\report.py --csv results\results_nhahang.csv --out results\report_nhahang
REM Benchmark kiem chung: Rovers (IPC 2023)
python eval\runner.py --timeout 300 --reps 3
python eval\report.py
REM Thi nghiem mo hinh PDDL sai (nhom nguyen nhan loi thu 3)
python eval\model_error_experiment.py
python eval\model_error_experiment.py --bench nhahang
echo Ket qua: results\report_nhahang\ (nha hang), results\report\ (Rovers), results\model_error\
pause
