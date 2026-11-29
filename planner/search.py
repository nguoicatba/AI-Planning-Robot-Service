"""Ba thuật toán tìm kiếm tự cài đặt, cùng một khung chọn nút:

- BFS  : chọn nút nông nhất (chỉ dùng g), không heuristic, tối ưu.
- A*   : f = g + h, tối ưu khi h chấp nhận được.
- GBFS : f = h, tham lam, nhanh nhưng không bảo đảm tối ưu.
"""
from __future__ import annotations

import heapq
import time
from collections import deque
from dataclasses import dataclass, field

from .grounding import Task

INF = float("inf")


@dataclass
class SearchResult:
    status: str                    # solved | unsolvable | timeout | node_limit
    plan: list[str] = field(default_factory=list)
    expanded: int = 0
    generated: int = 0
    search_time: float = 0.0
    h_init: float | None = None

    @property
    def cost(self):
        return len(self.plan) if self.status == "solved" else None


def _extract(task: Task, parent: dict, state: int) -> list[str]:
    plan = []
    while parent[state] is not None:
        prev, aid = parent[state]
        plan.append(task.actions[aid].name)
        state = prev
    return plan[::-1]


def bfs(task: Task, timeout: float = 300, max_nodes: int = 5_000_000) -> SearchResult:
    t0 = time.perf_counter()
    res = SearchResult("unsolvable")
    parent = {task.init: None}
    if task.is_goal(task.init):
        res.status = "solved"
        return res
    q = deque([task.init])
    while q:
        s = q.popleft()
        res.expanded += 1
        if res.expanded % 1000 == 0 and time.perf_counter() - t0 > timeout:
            res.status = "timeout"
            break
        for aid in task.applicable(s):
            t = task.apply(s, aid)
            if t in parent:
                continue
            parent[t] = (s, aid)
            res.generated += 1
            if task.is_goal(t):          # goal test khi sinh: vẫn tối ưu với unit cost
                res.status, res.plan = "solved", _extract(task, parent, t)
                res.search_time = time.perf_counter() - t0
                return res
            q.append(t)
        if len(parent) > max_nodes:
            res.status = "node_limit"
            break
    res.search_time = time.perf_counter() - t0
    return res


def best_first(task: Task, h, mode: str = "astar",
               timeout: float = 300, max_nodes: int = 5_000_000) -> SearchResult:
    """mode='astar': f = g + h ; mode='gbfs': f = h (hoà thì ưu tiên h nhỏ)."""
    t0 = time.perf_counter()
    res = SearchResult("unsolvable")
    h0 = h(task, task.init)
    res.h_init = h0
    if h0 == INF:
        res.search_time = time.perf_counter() - t0
        return res
    g = {task.init: 0}
    parent = {task.init: None}
    closed = set()
    counter = 0
    f0 = h0
    open_ = [(f0, h0, counter, task.init)]
    while open_:
        _, _, _, s = heapq.heappop(open_)
        if s in closed:
            continue
        if task.is_goal(s):
            res.status, res.plan = "solved", _extract(task, parent, s)
            break
        closed.add(s)
        res.expanded += 1
        if res.expanded % 200 == 0 and time.perf_counter() - t0 > timeout:
            res.status = "timeout"
            break
        gs = g[s]
        for aid in task.applicable(s):
            t = task.apply(s, aid)
            ng = gs + task.actions[aid].cost
            if t in closed and mode == "gbfs":
                continue
            if ng < g.get(t, INF):
                if t in closed:          # mở lại (heuristic không consistent)
                    closed.discard(t)
                g[t] = ng
                parent[t] = (s, aid)
                ht = h(task, t)
                res.generated += 1
                if ht == INF:
                    continue
                counter += 1
                f = ht if mode == "gbfs" else ng + ht
                heapq.heappush(open_, (f, ht, counter, t))
        if len(g) > max_nodes:
            res.status = "node_limit"
            break
    res.search_time = time.perf_counter() - t0
    return res
