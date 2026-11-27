"""Parser PDDL tối giản (STRIPS + typing) tự viết.

Hỗ trợ: :types (có phân cấp), :predicates, :constants, :action với
precondition là (and ...) các literal dương, effect là (and ...) gồm
literal dương và (not ...). Problem: :objects, :init, :goal (and ...).
"""
from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------- tokenizer
def _tokenize(text: str) -> list[str]:
    lines = [ln.split(";", 1)[0] for ln in text.splitlines()]
    text = " ".join(lines).lower()
    return text.replace("(", " ( ").replace(")", " ) ").split()


def _parse_sexpr(tokens: list[str]):
    stack: list[list] = [[]]
    for tok in tokens:
        if tok == "(":
            stack.append([])
        elif tok == ")":
            if len(stack) < 2:
                raise ValueError("Thừa dấu ')' trong file PDDL")
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(tok)
    if len(stack) != 1:
        raise ValueError("Thiếu dấu ')' trong file PDDL")
    if len(stack[0]) != 1:
        raise ValueError("File PDDL phải chứa đúng 1 biểu thức define")
    return stack[0][0]


def _typed_list(items: list[str]) -> list[tuple[str, str]]:
    """['a','b','-','t','c'] -> [('a','t'),('b','t'),('c','object')]"""
    out, pending, i = [], [], 0
    while i < len(items):
        if items[i] == "-":
            typ = items[i + 1]
            out.extend((p, typ) for p in pending)
            pending = []
            i += 2
        else:
            pending.append(items[i])
            i += 1
    out.extend((p, "object") for p in pending)
    return out


def _literals(expr) -> tuple[list[tuple], list[tuple]]:
    """Trả về (positive, negative) literal, mỗi literal là tuple (pred, *args)."""
    if not expr:
        return [], []
    if expr[0] == "and":
        pos, neg = [], []
        for sub in expr[1:]:
            p, n = _literals(sub)
            pos += p
            neg += n
        return pos, neg
    if expr[0] == "not":
        return [], [tuple(expr[1])]
    if expr[0] in ("increase", "decrease", "="):
        # :action-costs -> bỏ qua, mọi hành động coi như chi phí 1 (báo cáo dùng độ dài kế hoạch)
        return [], []
    return [tuple(expr)], []


# --------------------------------------------------------------- dataclasses
@dataclass
class Action:
    name: str
    params: list[tuple[str, str]]          # [(?x, type)]
    pre: list[tuple]
    add: list[tuple]
    delete: list[tuple]


@dataclass
class Domain:
    name: str
    type_parent: dict[str, str]
    predicates: dict[str, list[tuple[str, str]]]
    constants: list[tuple[str, str]]
    actions: list[Action]

    def subtypes(self, typ: str) -> set[str]:
        """Tập các type là typ hoặc con cháu của typ."""
        res = {typ}
        changed = True
        while changed:
            changed = False
            for child, parent in self.type_parent.items():
                if parent in res and child not in res:
                    res.add(child)
                    changed = True
        return res


@dataclass
class Problem:
    name: str
    domain_name: str
    objects: list[tuple[str, str]]
    init: set[tuple]
    goal: list[tuple]
    meta: dict = field(default_factory=dict)


# ------------------------------------------------------------------ parsers
def parse_domain(path: str) -> Domain:
    tree = _parse_sexpr(_tokenize(open(path, encoding="utf-8").read()))
    assert tree[0] == "define"
    name, type_parent, predicates, constants, actions = "", {}, {}, [], []
    for sec in tree[1:]:
        head = sec[0]
        if head == "domain":
            name = sec[1]
        elif head == ":types":
            for t, parent in _typed_list(sec[1:]):
                type_parent[t] = parent
        elif head == ":predicates":
            for p in sec[1:]:
                predicates[p[0]] = _typed_list(p[1:])
        elif head == ":constants":
            constants = _typed_list(sec[1:])
        elif head == ":action":
            aname, body = sec[1], sec[2:]
            fields = {body[i]: body[i + 1] for i in range(0, len(body), 2)}
            params = _typed_list(fields.get(":parameters", []))
            pre_pos, pre_neg = _literals(fields.get(":precondition", []))
            if pre_neg:
                raise NotImplementedError(
                    f"Action {aname}: negative precondition chưa được hỗ trợ")
            add, delete = _literals(fields.get(":effect", []))
            actions.append(Action(aname, params, pre_pos, add, delete))
    return Domain(name, type_parent, predicates, constants, actions)


def parse_problem(path: str) -> Problem:
    tree = _parse_sexpr(_tokenize(open(path, encoding="utf-8").read()))
    assert tree[0] == "define"
    name = dom = ""
    objects, init, goal = [], set(), []
    for sec in tree[1:]:
        head = sec[0]
        if head == "problem":
            name = sec[1]
        elif head == ":domain":
            dom = sec[1]
        elif head == ":objects":
            objects = _typed_list(sec[1:])
        elif head == ":init":
            # bỏ (= (total-cost) 0) của :action-costs
            init = {tuple(f) for f in sec[1:] if f and f[0] != "="}
        elif head == ":goal":
            goal, neg = _literals(sec[1])
            if neg:
                raise NotImplementedError("Goal âm chưa được hỗ trợ")
    return Problem(name, dom, objects, init, goal)
