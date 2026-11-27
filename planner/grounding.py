"""Grounding: chuyển action schema -> ground action, biểu diễn trạng thái bằng bitmask.

Ba bước giảm kích thước:
1. Gán tham số bằng backtracking, kiểm tra predicate TĨNH ngay khi đủ biến
   (predicate tĩnh = không xuất hiện trong effect của action nào).
2. Bỏ các fact tĩnh khỏi trạng thái (luôn đúng, không cần lưu).
3. Relaxed reachability: chỉ giữ action có precondition đạt được khi bỏ delete.
"""
from __future__ import annotations

from dataclasses import dataclass

from .pddl_parser import Domain, Problem


@dataclass
class GroundAction:
    name: str           # "move r1 a b l2 l1"
    pre: int            # bitmask
    add: int
    delete: int
    pre_ids: tuple      # danh sách id fact (dùng cho heuristic)
    add_ids: tuple
    cost: int = 1


@dataclass
class Task:
    facts: list[tuple]              # id -> fact
    fact_id: dict[tuple, int]
    actions: list[GroundAction]
    init: int
    goal: int
    goal_ids: tuple
    static: set[tuple]
    objects: dict[str, str]         # obj -> type
    trigger: dict[int, list[int]]   # fact id -> action ids (successor generator)

    def is_goal(self, state: int) -> bool:
        return state & self.goal == self.goal

    def applicable(self, state: int):
        seen = set()
        s = state
        while s:
            low = s & -s
            fid = low.bit_length() - 1
            s ^= low
            for aid in self.trigger.get(fid, ()):
                if aid in seen:
                    continue
                seen.add(aid)
                a = self.actions[aid]
                if state & a.pre == a.pre:
                    yield aid

    def apply(self, state: int, aid: int) -> int:
        a = self.actions[aid]
        return (state & ~a.delete) | a.add

    def state_facts(self, state: int) -> list[tuple]:
        out, s = [], state
        while s:
            low = s & -s
            out.append(self.facts[low.bit_length() - 1])
            s ^= low
        return out


def _substitute(lit: tuple, binding: dict) -> tuple:
    return (lit[0],) + tuple(binding.get(a, a) for a in lit[1:])


def ground(domain: Domain, problem: Problem) -> Task:
    objects = dict(domain.constants)
    objects.update(dict(problem.objects))
    by_type: dict[str, list[str]] = {}
    for t in set(objects.values()) | set(domain.type_parent) | {"object"}:
        sub = domain.subtypes(t)
        by_type[t] = sorted(o for o, ot in objects.items() if ot in sub)

    fluent_preds = {lit[0] for a in domain.actions for lit in a.add + a.delete}
    static = {f for f in problem.init if f[0] not in fluent_preds}

    ground_list: list[tuple[str, list, list, list]] = []
    for act in domain.actions:
        params = [p for p, _ in act.params]
        static_pre = [l for l in act.pre if l[0] not in fluent_preds]
        # với mỗi literal tĩnh: chỉ số tham số cuối cùng mà nó cần
        checks: dict[int, list[tuple]] = {}
        for lit in static_pre:
            idx = max((params.index(a) for a in lit[1:] if a in params), default=-1)
            checks.setdefault(idx, []).append(lit)
        for lit in checks.get(-1, []):
            if lit not in static:
                break
        else:
            binding: dict[str, str] = {}

            def bt(i: int):
                if i == len(params):
                    pre = [_substitute(l, binding) for l in act.pre if l[0] in fluent_preds]
                    add = [_substitute(l, binding) for l in act.add]
                    dele = [_substitute(l, binding) for l in act.delete]
                    args = " ".join(binding[p] for p in params)
                    ground_list.append((f"{act.name} {args}".strip(), pre, add, dele))
                    return
                pname, ptype = act.params[i]
                for obj in by_type.get(ptype, []):
                    binding[pname] = obj
                    if all(_substitute(l, binding) in static for l in checks.get(i, [])):
                        bt(i + 1)
                binding.pop(pname, None)   # type có thể không có object nào

            bt(0)

    # ---- relaxed reachability
    reached = {f for f in problem.init if f[0] in fluent_preds}
    remaining = list(range(len(ground_list)))
    useful = []
    changed = True
    while changed:
        changed = False
        nxt = []
        for gi in remaining:
            _, pre, add, _ = ground_list[gi]
            if all(p in reached for p in pre):
                useful.append(gi)
                for f in add:
                    if f not in reached:
                        reached.add(f)
                        changed = True
            else:
                nxt.append(gi)
        remaining = nxt

    facts = sorted(reached)
    for g in problem.goal:  # goal không đạt được vẫn cần id để báo vô nghiệm
        if g not in reached and g not in static:
            facts.append(g)
    fact_id = {f: i for i, f in enumerate(facts)}

    def mask(lits):
        m = 0
        for l in lits:
            if l in fact_id:
                m |= 1 << fact_id[l]
        return m

    actions = []
    for gi in sorted(useful):
        name, pre, add, dele = ground_list[gi]
        add = [f for f in add if f in fact_id]
        dele = [f for f in dele if f in fact_id]
        actions.append(GroundAction(name, mask(pre), mask(add), mask(dele),
                                    tuple(fact_id[p] for p in pre),
                                    tuple(fact_id[f] for f in add)))

    # successor generator: mỗi action gắn với precondition "hiếm" nhất
    freq: dict[int, int] = {}
    for a in actions:
        for p in a.pre_ids:
            freq[p] = freq.get(p, 0) + 1
    trigger: dict[int, list[int]] = {}
    always = []
    for aid, a in enumerate(actions):
        if a.pre_ids:
            key = min(a.pre_ids, key=lambda p: freq[p])
            trigger.setdefault(key, []).append(aid)
        else:
            always.append(aid)
    if always:  # action không có precondition: gắn vào mọi fact (hiếm gặp)
        for fid in range(len(facts)):
            trigger.setdefault(fid, []).extend(always)

    goal_fluent = [g for g in problem.goal if g not in static]
    return Task(facts, fact_id, actions,
                init=mask(f for f in problem.init if f in fact_id),
                goal=mask(goal_fluent),
                goal_ids=tuple(fact_id[g] for g in goal_fluent),
                static=static, objects=objects, trigger=trigger)
