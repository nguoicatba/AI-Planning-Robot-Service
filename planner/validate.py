"""Validator độc lập (không dùng grounding/bitmask): mô phỏng plan trên tập fact.

Dùng khi chưa cài VAL. Khi có VAL, runner ưu tiên VAL (kiểm chứng độc lập hơn).
"""
from __future__ import annotations

from .pddl_parser import Domain, Problem


def validate_plan(domain: Domain, problem: Problem, plan: list[str]) -> tuple[bool, str]:
    actions = {a.name: a for a in domain.actions}
    state = set(problem.init)
    for step, line in enumerate(plan, 1):
        parts = line.strip("() ").lower().split()
        name, args = parts[0], parts[1:]
        if name not in actions:
            return False, f"Bước {step}: action không tồn tại '{name}'"
        act = actions[name]
        if len(args) != len(act.params):
            return False, f"Bước {step}: sai số tham số cho {name}"
        b = {p: a for (p, _), a in zip(act.params, args)}
        sub = lambda l: (l[0],) + tuple(b.get(x, x) for x in l[1:])
        missing = [sub(l) for l in act.pre if sub(l) not in state]
        if missing:
            return False, f"Bước {step} ({line}): thiếu precondition {missing}"
        state -= {sub(l) for l in act.delete}
        state |= {sub(l) for l in act.add}
    unmet = [g for g in problem.goal if g not in state]
    if unmet:
        return False, f"Plan kết thúc nhưng chưa đạt goal: {unmet}"
    return True, "OK"
