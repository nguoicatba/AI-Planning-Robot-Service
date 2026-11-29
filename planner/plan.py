"""CLI chạy planner tự cài.

Ví dụ:
  python -m planner.plan nhahang/domain.pddl nhahang/problems/p03.pddl --search astar
  python -m planner.plan nhahang/domain.pddl nhahang/problems/p03.pddl --search gbfs -o plan.txt
  python -m planner.plan nhahang/domain.pddl nhahang/problems/p03.pddl --search bfs
"""
from __future__ import annotations

import argparse
import json
import time

from .grounding import ground
from .heuristics import make_heuristic
from .pddl_parser import parse_domain, parse_problem
from .search import best_first, bfs
from .validate import validate_plan


def solve(domain_path, problem_path, search="astar", heuristic="domain", timeout=300.0):
    t0 = time.perf_counter()
    dom, prob = parse_domain(domain_path), parse_problem(problem_path)
    task = ground(dom, prob)
    t_ground = time.perf_counter() - t0
    if search == "bfs":
        res = bfs(task, timeout=timeout - t_ground)
    else:
        h = make_heuristic(heuristic, task)
        res = best_first(task, h, mode=search, timeout=timeout - t_ground)
    valid, msg = (validate_plan(dom, prob, res.plan) if res.status == "solved"
                  else (False, "no plan"))
    return {
        "status": res.status, "plan": res.plan, "plan_length": res.cost,
        "expanded": res.expanded, "generated": res.generated,
        "ground_time": round(t_ground, 4), "search_time": round(res.search_time, 4),
        "total_time": round(time.perf_counter() - t0, 4),
        "n_facts": len(task.facts), "n_actions": len(task.actions),
        "h_init": res.h_init, "valid": valid, "validate_msg": msg,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("domain")
    ap.add_argument("problem")
    ap.add_argument("--search", default="astar", choices=["bfs", "astar", "gbfs"])
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("-o", "--out", help="ghi plan ra file (định dạng IPC, đọc được bằng VAL)")
    a = ap.parse_args()
    r = solve(a.domain, a.problem, a.search, "domain", a.timeout)
    if a.out and r["plan"]:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write("\n".join(f"({s})" for s in r["plan"]) + "\n")
    show = {k: v for k, v in r.items() if k != "plan"}
    print(json.dumps(show, ensure_ascii=False, indent=2))
    if r["plan"]:
        print("\nPlan:")
        for i, s in enumerate(r["plan"], 1):
            print(f"{i:3d}. ({s})")


if __name__ == "__main__":
    main()
