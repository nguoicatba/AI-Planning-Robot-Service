"""Chạy toàn bộ thực nghiệm: mọi planner × mọi problem, có timeout, ghi CSV.

Ví dụ:
  python eval/runner.py                                   # mọi planner tự cài, timeout 300s
  python eval/runner.py --planners astar_hff gbfs_domain --problems e03 e06
  python eval/runner.py --timeout 60 --reps 3

Fast Downward (baseline) — một trong ba cách:
  pip install up-fast-downward          -> runner TỰ DÒ, không cần cấu hình (dễ nhất, có bản Windows)
  FD_MODE=docker                        -> dùng image aibasel/downward
  FD_MODE=local  FD_PATH=/path/fast-downward.py
VAL (tuỳ chọn): VAL_PATH=/path/Validate (Windows: Validate.exe). Không có thì dùng validator tự viết.
"""
from __future__ import annotations

import argparse
import csv
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from planner.pddl_parser import parse_domain, parse_problem  # noqa: E402
from planner.plan import solve  # noqa: E402
from planner.validate import validate_plan  # noqa: E402

# tên -> (search, heuristic, weight)
OWN_PLANNERS = {
    "bfs":          ("bfs", None, 1.0),
    "astar_blind":  ("astar", "blind", 1.0),
    "astar_hmax":   ("astar", "hmax", 1.0),    # tối ưu (h_max admissible)
    "astar_hadd":   ("astar", "hadd", 1.0),
    "astar_hff":    ("astar", "hff", 1.0),
    "wastar_hff":   ("wastar", "hff", 2.0),
    "gbfs_hff":     ("gbfs", "hff", 1.0),
    "gbfs_domain":  ("gbfs", "domain", 1.0),
    "astar_domain": ("astar", "domain", 1.0),
}
FD_PLANNERS = {
    "fd_lama":  ["--alias", "lama-first"],
    "fd_lmcut": ["--search", "astar(lmcut())"],   # tối ưu, dùng làm chuẩn độ dài plan
}
FIELDS = ["planner", "problem", "rep", "status", "plan_length", "expanded", "generated",
          "ground_time", "search_time", "total_time", "n_facts", "n_actions",
          "valid", "validator", "note"]


# ------------------------------------------------------------ own planners
def _worker(q, domain, problem, search, h, w, timeout):
    try:
        q.put(solve(domain, problem, search, h or "hff", w, timeout))
    except Exception as e:  # noqa: BLE001
        q.put({"status": "error", "note": repr(e)})


def run_own(name, domain, problem, timeout):
    search, h, w = OWN_PLANNERS[name]
    q = mp.Queue()
    p = mp.Process(target=_worker, args=(q, domain, problem, search, h, w, timeout))
    t0 = time.perf_counter()
    p.start()
    p.join(timeout + 5)              # cứng: giết process nếu vượt timeout
    if p.is_alive():
        p.terminate()
        p.join()
        return {"status": "timeout", "total_time": round(time.perf_counter() - t0, 3)}
    if q.empty():
        return {"status": "error", "note": f"exitcode={p.exitcode} (có thể hết RAM)"}
    return q.get()


# ----------------------------------------------------------- fast downward
def _pip_fd_path():
    """Fast Downward cài bằng `pip install up-fast-downward` (có sẵn bản build cho Windows/Linux/macOS)."""
    import importlib.util
    spec = importlib.util.find_spec("up_fast_downward")      # không import (không cần unified_planning)
    if spec and spec.submodule_search_locations:
        p = Path(list(spec.submodule_search_locations)[0]) / "downward" / "fast-downward.py"
        if p.exists():
            return str(p)
    return None


def fd_available() -> bool:
    """Ưu tiên: FD_MODE=docker | FD_MODE=local + FD_PATH | tự dò gói pip up-fast-downward."""
    mode = os.environ.get("FD_MODE")
    if mode == "docker":
        return shutil.which("docker") is not None
    if mode == "local" and Path(os.environ.get("FD_PATH", "")).exists():
        return True
    pip_fd = _pip_fd_path()
    if pip_fd:
        os.environ["FD_MODE"], os.environ["FD_PATH"] = "local", pip_fd
        return True
    return False


def run_fd(name, domain, problem, timeout):
    mode = os.environ["FD_MODE"]
    work = Path(tempfile.mkdtemp(prefix="fd_"))
    shutil.copy(domain, work / "domain.pddl")
    shutil.copy(problem, work / "problem.pddl")
    if mode == "docker":
        cmd = ["docker", "run", "--rm", "-v", f"{work}:/work", "-w", "/work",
               "aibasel/downward"]
        files = ["/work/domain.pddl", "/work/problem.pddl"]
    else:
        cmd = [sys.executable, os.environ["FD_PATH"]]
        files = ["domain.pddl", "problem.pddl"]
    args = FD_PLANNERS[name]
    full = cmd + (args[:2] + files if args[0] == "--alias" else files + args)
    t0 = time.perf_counter()
    try:
        out = subprocess.run(full, cwd=work, capture_output=True, text=True,
                             timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "total_time": timeout}
    elapsed = time.perf_counter() - t0
    res = {"total_time": round(elapsed, 4)}
    grab = lambda pat: (m.group(1) if (m := re.search(pat, out)) else None)
    res["expanded"] = grab(r"Expanded (\d+) state")
    res["generated"] = grab(r"Generated (\d+) state")
    res["search_time"] = grab(r"Search time: ([\d.]+)s")
    plan_file = work / "sas_plan"
    if "Solution found" in out and plan_file.exists():
        plan = [ln.strip()[1:-1] for ln in plan_file.read_text().splitlines()
                if ln.startswith("(")]
        res.update(status="solved", plan=plan, plan_length=len(plan))
    else:
        res["status"] = "unsolvable" if "unsolvable" in out.lower() else "failed"
    shutil.rmtree(work, ignore_errors=True)
    return res


# -------------------------------------------------------------- validation
def validate(domain, problem, plan):
    val = os.environ.get("VAL_PATH")
    if val and Path(val).exists():
        with tempfile.NamedTemporaryFile("w", suffix=".plan", delete=False) as f:
            f.write("\n".join(f"({s})" for s in plan) + "\n")
        out = subprocess.run([val, domain, problem, f.name],
                             capture_output=True, text=True).stdout
        os.unlink(f.name)
        return ("Plan valid" in out), "VAL"
    ok, _ = validate_plan(parse_domain(domain), parse_problem(problem), plan)
    return ok, "own"


# -------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", default=str(ROOT / "domain" / "domain.pddl"))
    ap.add_argument("--problems", nargs="*", help="vd: e03 e06 (mặc định: tất cả)")
    ap.add_argument("--bench", default="rovers", choices=["rovers", "barman", "nhahang"],
                    help="rovers: domain/ + problems/ · barman: benchmarks/barman/ · "
                         "nhahang: nhahang/ (domain tự thiết kế)")
    ap.add_argument("--planners", nargs="*", help="mặc định: mọi planner tự cài (+FD nếu có)")
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--reps", type=int, default=1, help="số lần lặp mỗi cặp")
    ap.add_argument("--out", default=str(ROOT / "results" / "results.csv"))
    a = ap.parse_args()

    if a.bench == "barman":
        pdir = ROOT / "benchmarks" / "barman"
        if a.domain == str(ROOT / "domain" / "domain.pddl"):
            a.domain = str(pdir / "domain.pddl")
        probs = sorted(pdir.glob("b[0-9]*.pddl"))
    elif a.bench == "nhahang":
        pdir = ROOT / "nhahang" / "problems"
        if a.domain == str(ROOT / "domain" / "domain.pddl"):
            a.domain = str(ROOT / "nhahang" / "domain.pddl")
        probs = sorted(pdir.glob("p[0-9]*.pddl"))
    else:
        pdir = ROOT / "problems"
        probs = sorted(pdir.glob("[em][0-9]*.pddl"))   # e03..e30 (bộ chính) + m01..m05 (mở rộng)
    if a.problems:
        probs = [pdir / f"{p}.pddl" for p in a.problems]
    planners = a.planners or (list(OWN_PLANNERS) + (list(FD_PLANNERS) if fd_available() else []))
    if a.bench == "barman":   # heuristic riêng miền chỉ viết cho Rovers và nhà hàng
        planners = [p for p in planners if "domain" not in p]
    if not fd_available():
        print("[i] Không thấy Fast Downward (pip install up-fast-downward, hoặc đặt FD_MODE) -> chỉ chạy planner tự cài.")

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        wr.writeheader()
        for prob in probs:
            failed_before = set()
            for name in planners:
                for rep in range(1, a.reps + 1):
                    if name in failed_before:   # đã timeout ở lần trước -> bỏ qua lần lặp
                        break
                    runner = run_fd if name in FD_PLANNERS else run_own
                    r = runner(name, a.domain, str(prob), a.timeout)
                    if r.get("status") == "solved":
                        r["valid"], r["validator"] = validate(a.domain, str(prob), r["plan"])
                    else:
                        failed_before.add(name)
                    r.update(planner=name, problem=prob.stem, rep=rep)
                    wr.writerow(r)
                    f.flush()
                    print(f"{prob.stem:5s} {name:13s} rep{rep} {r.get('status'):10s} "
                          f"len={r.get('plan_length')} exp={r.get('expanded')} "
                          f"t={r.get('total_time')} valid={r.get('valid')}")
    print(f"\nĐã ghi {a.out}")


if __name__ == "__main__":
    mp.freeze_support()   # cần cho Windows
    main()
