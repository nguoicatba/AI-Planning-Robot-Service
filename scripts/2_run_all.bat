@echo off
REM [2] Chay toan bo thuc nghiem + xuat bao cao (Windows)
REM Fast Downward (baseline): cai san qua requirements.txt (up-fast-downward), runner tu do -> KHONG can Docker.
cd /d "%~dp0.."
call .venv\Scripts\activate.bat
REM Domain tu thiet ke: robot nha hang
python eval\runner.py --bench nhahang --timeout 300 --reps 3 --out results\results_nhahang.csv
python eval\report.py --csv results\results_nhahang.csv --out results\report_nhahang
REM Benchmark 1: Rovers (IPC 2023)
python eval\runner.py --timeout 300 --reps 3
python eval\report.py
REM Benchmark 2: Barman (robot pha che, IPC 2011)
python eval\runner.py --bench barman --timeout 300 --reps 3 --out results\results_barman.csv
python eval\report.py --csv results\results_barman.csv --out results\report_barman
REM Thi nghiem mo hinh PDDL sai (nhom nguyen nhan loi thu 3)
python eval\model_error_experiment.py
python eval\model_error_experiment.py --bench nhahang
echo Ket qua: results\report_nhahang\ (nha hang), results\report\ (Rovers), results\report_barman\ (Barman), results\model_error\
pause
