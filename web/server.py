"""Server demo Đề tài 6 — robot phục vụ nhà hàng.

Chạy:  python web/server.py          (hoặc double-click demo.bat)  ->  http://localhost:8000

Giao diện là trang tĩnh web/static/index.html (mô phỏng kế hoạch trên lưới); server chỉ
cung cấp dữ liệu bài toán và gọi planner (cùng code với phần thực nghiệm).
"""
from __future__ import annotations

import sys
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.runner import FD_PLANNERS, OWN_PLANNERS, fd_available, run_fd, run_own  # noqa: E402
from planner.grounding import ground  # noqa: E402
from planner.pddl_parser import parse_domain, parse_problem  # noqa: E402
from planner.validate import validate_plan  # noqa: E402

DOMAIN = ROOT / "nhahang" / "domain.pddl"
PROB_DIR = ROOT / "nhahang" / "problems"
STATIC = Path(__file__).resolve().parent / "static"

# Cấu hình hiển thị trên giao diện (tên trùng với runner để khớp bảng kết quả)
CONFIGS = {
    "astar_domain": ("A* + heuristic riêng miền", "tối ưu"),
    "bfs": ("BFS (không heuristic)", "tối ưu"),
    "astar_hmax": ("A* + h_max", "tối ưu"),
    "astar_hff": ("A* + h_FF", "không bảo đảm tối ưu"),
    "wastar_hff": ("Weighted A* (w=2) + h_FF", "≤ 2 × tối ưu"),
    "gbfs_hff": ("GBFS + h_FF", "nhanh, không tối ưu"),
    "gbfs_domain": ("GBFS + heuristic riêng miền", "nhanh, không tối ưu"),
    "fd_lmcut": ("Fast Downward A* + LM-cut", "baseline, tối ưu"),
    "fd_lama": ("Fast Downward LAMA", "baseline, nhanh"),
}

app = FastAPI(title="Demo robot nhà hàng")


# ------------------------------------------------------------------ dữ liệu bài toán
@lru_cache(maxsize=32)
def load(name: str):
    path = PROB_DIR / f"{name}.pddl"
    if not path.exists():
        raise HTTPException(404, f"không có bài {name}")
    dom = parse_domain(str(DOMAIN))
    prob = parse_problem(str(path))
    return path, dom, prob, ground(dom, prob)


def nfc(s: str) -> str:
    """Gộp dấu tiếng Việt về dạng dựng sẵn (NFC) để hiển thị đúng trong font monospace."""
    return unicodedata.normalize("NFC", s)


def fact_str(f) -> str:
    return " ".join(f)


def read_grid(text: str) -> list[str]:
    """Bản đồ lưới do bộ sinh ghi ở đầu file problem (các dòng ';; | ...')."""
    return [ln[5:].rstrip("\n") for ln in text.splitlines() if ln.startswith(";; | ")]


def dish_source(grid: list[str], stat) -> dict:
    """Món lấy ở bếp hay quầy bar: xem ô lấy món (lay-tai) nằm cạnh ô K hay ô B."""
    def kind(cell):
        _, r, c = cell.split("-")
        r, c = int(r), int(c)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0]) and grid[r + dr][c + dc] in "KB":
                return "quay-bar" if grid[r + dr][c + dc] == "B" else "bep"
        return "bep"
    return {f[1]: kind(f[2]) for f in stat if f[0] == "lay-tai"}


def problem_data(name: str) -> dict:
    path, _, prob, task = load(name)
    text = path.read_text(encoding="utf-8")
    grid = read_grid(text)
    tcells = [[r, c] for r, line in enumerate(grid) for c, ch in enumerate(line) if ch == "T"]
    objs, stat = task.objects, task.static
    kinds = defaultdict(list)
    for o, t in prob.objects:
        kinds[t].append(o)
    full = max((int(f[1][1:]) for f in stat if f[0] == "pin-day"), default=20)
    return {
        "name": name,
        "counts": {k: len(v) for k, v in kinds.items() if k != "muc-pin"},
        "battery_full": full,
        "robots": sorted(o for o, t in objs.items() if t == "robot"),
        "slots": {r: sorted(f[1] for f in stat if f[0] == "ngan-cua" and f[2] == r)
                  for r in (o for o, t in objs.items() if t == "robot")},
        "tables": {f[1]: f[2] for f in stat if f[0] == "ban-tai"},
        "dish_owner": {f[1]: f[2] for f in stat if f[0] == "mon-cua"},
        "dish_place": dish_source(grid, stat),
        "goal": [fact_str(task.facts[g]) for g in task.goal_ids],
        "init": sorted(fact_str(f) for f in task.state_facts(task.init)),
        "n_facts": len(task.facts),
        "n_actions": len(task.actions),
        "grid": grid,
        "table_cells": {f"ban{i}": rc for i, rc in enumerate(tcells, 1)},
        "pddl": nfc(text),
    }


def states_of(name: str, plan: list[str]) -> list[list[str]]:
    _, _, _, task = load(name)
    by_name = {a.name: i for i, a in enumerate(task.actions)}
    s = task.init
    out = [sorted(fact_str(f) for f in task.state_facts(s))]
    for step in plan:
        s = task.apply(s, by_name[step])
        out.append(sorted(fact_str(f) for f in task.state_facts(s)))
    return out


# ------------------------------------------------------------------ API
@app.get("/api/info")
def info():
    fd = fd_available()
    return {
        "configs": [{"id": k, "label": v[0], "note": v[1], "available": k in OWN_PLANNERS or fd}
                    for k, v in CONFIGS.items()],
        "problems": [problem_summary(p.stem) for p in sorted(PROB_DIR.glob("p[0-9]*.pddl"))],
        "fd": fd,
    }


@lru_cache(maxsize=32)
def problem_summary(name: str) -> dict:
    d = problem_data(name)
    return {"name": name, **d["counts"], "battery": d["battery_full"], "goal": len(d["goal"]),
            "n_facts": d["n_facts"], "n_actions": d["n_actions"]}


@app.get("/api/problem/{name}")
def problem(name: str):
    return problem_data(name)


class SolveReq(BaseModel):
    problem: str
    config: str = "astar_domain"
    timeout: float = 30.0


@app.post("/api/solve")
def api_solve(req: SolveReq):
    path, dom, prob, _ = load(req.problem)
    if req.config in OWN_PLANNERS:
        r = run_own(req.config, str(DOMAIN), str(path), req.timeout)
    elif req.config in FD_PLANNERS and fd_available():
        r = run_fd(req.config, str(DOMAIN), str(path), req.timeout)
    else:
        raise HTTPException(400, f"cấu hình không chạy được: {req.config}")
    plan = r.get("plan") or []
    out = {k: r.get(k) for k in ("status", "plan_length", "expanded", "generated", "total_time",
                                 "search_time", "ground_time", "h_init", "note")}
    out["config"] = req.config
    out["plan"] = plan
    if r.get("status") == "solved":
        ok, msg = validate_plan(dom, prob, plan)
        out["valid"], out["validate_msg"] = ok, msg
        out["states"] = states_of(req.problem, plan)
    return out


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
app.mount("/icons", StaticFiles(directory=ROOT / "assets" / "icons"), name="icons")


if __name__ == "__main__":
    import argparse
    import threading
    import webbrowser

    import uvicorn

    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    if not a.no_browser:
        threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{a.port}")).start()
    uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="warning")
