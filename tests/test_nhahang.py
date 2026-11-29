"""Test cho domain tự thiết kế robot-nha-hang. Chạy: python -m pytest -q tests/test_nhahang.py"""
from pathlib import Path

import pytest

from planner.grounding import ground
from planner.heuristics import RestaurantHeuristic, make_heuristic
from planner.pddl_parser import parse_domain, parse_problem
from planner.plan import solve

ROOT = Path(__file__).resolve().parents[1] / "nhahang"
DOMAIN = str(ROOT / "domain.pddl")
PROBS = sorted((ROOT / "problems").glob("p*.pddl"))
OPT = {"p01": 8, "p02": 19, "p03": 24, "p04": 36}   # độ dài tối ưu (A* + heuristic admissible, khớp BFS)


def test_domain_11_actions_with_pre_and_effect():
    acts = parse_domain(DOMAIN).actions
    assert len(acts) == 11
    for a in acts:
        assert a.pre and (a.add or a.delete), a.name


def test_ten_problems_growing():
    assert len(PROBS) == 10
    dom = parse_domain(DOMAIN)
    sizes = [len(ground(dom, parse_problem(str(p))).actions) for p in PROBS]
    assert sizes[-1] > 5 * sizes[0]


def test_domain_heuristic_selected():
    task = ground(parse_domain(DOMAIN), parse_problem(str(PROBS[0])))
    assert isinstance(make_heuristic("domain", task), RestaurantHeuristic)


@pytest.mark.parametrize("name", list(OPT))
def test_astar_domain_is_optimal(name):
    p = str(ROOT / "problems" / f"{name}.pddl")
    r = solve(DOMAIN, p, "astar", "domain", timeout=60)
    assert r["valid"] and r["plan_length"] == OPT[name]


def test_h_init_never_exceeds_optimal():
    for name, opt in OPT.items():
        task = ground(parse_domain(DOMAIN), parse_problem(str(ROOT / "problems" / f"{name}.pddl")))
        assert RestaurantHeuristic(task)(task, task.init) <= opt


def _leading_violations(plan):
    """Các bước robot làm việc khác ngoài di/xep-ban trong lúc đang dẫn khách."""
    leading, bad = {}, []
    for i, a in enumerate(plan, 1):
        name, *args = a.strip("()").split()
        if name == "don-khach":
            leading[args[0]] = args[1]
        elif name == "xep-ban":
            leading.pop(args[0], None)
        elif name != "di" and args and args[0] in leading:
            bad.append((i, name))
    return bad


@pytest.mark.parametrize("name", ["p03", "p05", "p06"])
def test_robot_only_moves_or_seats_while_leading(name):
    p = str(ROOT / "problems" / f"{name}.pddl")
    r = solve(DOMAIN, p, "gbfs", "domain", timeout=60)
    assert r["valid"] and not _leading_violations(r["plan"])
