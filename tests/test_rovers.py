"""Test cho bộ chính Rovers (IPC 2023 Learning Track). Chạy: python -m pytest -q"""
from pathlib import Path

import pytest

from planner.grounding import ground
from planner.heuristics import make_heuristic
from planner.pddl_parser import parse_domain, parse_problem
from planner.plan import solve
from planner.validate import validate_plan

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = str(ROOT / "domain" / "domain.pddl")
SMALL = {n: str(ROOT / "tests" / "data" / f"rovers_easy_{n}.pddl")
         for n in ["p01", "p02", "p04", "p05", "p09"]}     # bài nhỏ, BFS giải trong < 2 s
MAIN = sorted((ROOT / "problems").glob("e*.pddl"))
ALL = sorted((ROOT / "problems").glob("[em][0-9]*.pddl"))


def test_domain_has_at_least_8_actions():
    assert len(parse_domain(DOMAIN).actions) >= 8


def test_every_action_has_pre_and_effect():
    for a in parse_domain(DOMAIN).actions:
        assert a.pre and (a.add or a.delete), a.name


def test_problem_set_size_and_growth():
    """≥10 bài trong bộ chính, độ phức tạp (số action ground) tăng dần theo xu hướng."""
    assert len(MAIN) >= 10
    dom = parse_domain(DOMAIN)
    sizes = [len(ground(dom, parse_problem(str(p))).actions) for p in ALL]
    assert sizes[-1] > 10 * sizes[0]


@pytest.mark.parametrize("search,h", [("bfs", None), ("astar", "hmax"), ("astar", "hff"),
                                      ("gbfs", "hff"), ("astar", "domain"), ("gbfs", "domain")])
def test_small_problem_solved_and_valid(search, h):
    r = solve(DOMAIN, SMALL["p01"], search, h or "hff", timeout=30)
    assert r["status"] == "solved" and r["valid"]


@pytest.mark.parametrize("name", list(SMALL))
def test_domain_heuristic_admissible_and_optimal(name):
    """A* + heuristic riêng miền phải cho đúng độ dài tối ưu của BFS, và h(init) <= h*."""
    opt = solve(DOMAIN, SMALL[name], "bfs", timeout=120)["plan_length"]
    r = solve(DOMAIN, SMALL[name], "astar", "domain", timeout=120)
    assert r["valid"] and r["plan_length"] == opt
    task = ground(parse_domain(DOMAIN), parse_problem(SMALL[name]))
    assert make_heuristic("domain", task)(task, task.init) <= opt


def test_optimal_planners_agree():
    a = solve(DOMAIN, SMALL["p04"], "bfs", timeout=60)["plan_length"]
    b = solve(DOMAIN, SMALL["p04"], "astar", "hmax", timeout=60)["plan_length"]
    assert a == b


def test_validator_rejects_bad_plan():
    ok, _ = validate_plan(parse_domain(DOMAIN), parse_problem(SMALL["p01"]),
                          ["communicate_soil_data rover0 general waypoint0 waypoint0 waypoint1"])
    assert not ok


# ------------------------------------------------------------------ bộ thứ hai: Barman
BARMAN = ROOT / "benchmarks" / "barman"


def test_barman_domain_and_problems():
    dom = parse_domain(str(BARMAN / "domain.pddl"))          # có :action-costs -> parser bỏ qua chi phí
    assert len(dom.actions) >= 8
    probs = sorted(BARMAN.glob("b[0-9]*.pddl"))
    assert len(probs) >= 10
    sizes = [len(ground(dom, parse_problem(str(p))).actions) for p in probs]
    assert sizes[-1] > sizes[0]


def test_barman_domain_heuristic_not_available():
    task = ground(parse_domain(str(BARMAN / "domain.pddl")), parse_problem(str(BARMAN / "b01.pddl")))
    with pytest.raises(ValueError):
        make_heuristic("domain", task)


def test_model_error_missing_delete_is_caught_by_validator(tmp_path):
    """Lỗi mô hình M1: quên (not (calibrated ?i ?r)) -> kế hoạch ngắn hơn và bị validator (domain gốc) từ chối."""
    bad = tmp_path / "bad.pddl"
    bad.write_text(open(DOMAIN, encoding="utf-8").read().replace("(not (calibrated ?i ?r))", ""), encoding="utf-8")
    r = solve(str(bad), SMALL["p02"], "bfs", timeout=60)
    assert r["status"] == "solved" and r["plan_length"] < 16
    ok, _ = validate_plan(parse_domain(DOMAIN), parse_problem(SMALL["p02"]), r["plan"])
    assert not ok


def test_model_error_missing_add_gives_unsolvable(tmp_path):
    """Lỗi mô hình M4: quên (have_image ...) -> planner báo vô nghiệm trên bài IPC (vốn có nghiệm)."""
    bad = tmp_path / "bad.pddl"
    txt = open(DOMAIN, encoding="utf-8").read()
    bad.write_text(txt.replace("(have_image ?r ?o ?m)\n    (not (calibrated", "(not (calibrated"), encoding="utf-8")
    assert solve(str(bad), SMALL["p09"], "bfs", timeout=60)["status"] == "unsolvable"
