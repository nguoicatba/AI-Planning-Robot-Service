"""Heuristic cho tìm kiếm trạng thái.

- h_blind : 0 nếu là goal, ngược lại 1           (admissible)
- h_goalcount: số goal chưa đạt                   (không admissible khi 1 action đạt nhiều goal; ở miền này admissible)
- h_max   : relaxed, chi phí = max precondition   (admissible)
- h_add   : relaxed, chi phí = tổng precondition  (không admissible, thông tin tốt)
- h_ff    : độ dài relaxed plan trích từ best supporter của h_add (không admissible)
- h_domain: heuristic riêng miền (RoversHeuristic cho Rovers, RestaurantHeuristic cho robot-nha-hang)
"""
from __future__ import annotations

import heapq
from collections import deque

from .grounding import Task

INF = float("inf")


def h_blind(task: Task, state: int) -> float:
    return 0 if task.is_goal(state) else 1


def h_goalcount(task: Task, state: int) -> float:
    return sum(1 for g in task.goal_ids if not (state >> g) & 1)


class RelaxedHeuristic:
    """Tính h_max / h_add / h_ff bằng Dijkstra tổng quát trên bài toán relaxed."""

    def __init__(self, task: Task, mode: str = "add"):
        assert mode in ("max", "add", "ff")
        self.task, self.mode = task, mode
        n = len(task.facts)
        self.pre_of = [[] for _ in range(n)]   # fact -> action có fact trong pre
        for aid, a in enumerate(task.actions):
            for p in a.pre_ids:
                self.pre_of[p].append(aid)
        self.no_pre = [aid for aid, a in enumerate(task.actions) if not a.pre_ids]

    def __call__(self, task: Task, state: int) -> float:
        t = self.task
        n = len(t.facts)
        cost = [INF] * n
        supporter = [-1] * n
        unsat = [len(a.pre_ids) for a in t.actions]
        acc = [0.0] * len(t.actions)
        pq = []
        s = state
        while s:
            low = s & -s
            f = low.bit_length() - 1
            s ^= low
            cost[f] = 0
            heapq.heappush(pq, (0, f))
        for aid in self.no_pre:
            self._fire(aid, 0, cost, supporter, pq)
        goals_left = {g for g in t.goal_ids if cost[g] > 0}
        is_max = self.mode == "max"
        while pq and goals_left:
            c, f = heapq.heappop(pq)
            if c > cost[f]:
                continue
            goals_left.discard(f)
            for aid in self.pre_of[f]:
                acc[aid] = max(acc[aid], c) if is_max else acc[aid] + c
                unsat[aid] -= 1
                if unsat[aid] == 0:
                    self._fire(aid, acc[aid], cost, supporter, pq)
        if any(cost[g] == INF for g in t.goal_ids):
            return INF
        if self.mode == "max":
            return max((cost[g] for g in t.goal_ids), default=0)
        if self.mode == "add":
            return sum(cost[g] for g in t.goal_ids)
        # FF: trích relaxed plan
        plan, stack = set(), [g for g in t.goal_ids if cost[g] > 0]
        seen = set()
        while stack:
            f = stack.pop()
            if f in seen:
                continue
            seen.add(f)
            aid = supporter[f]
            if aid < 0 or aid in plan:
                continue
            plan.add(aid)
            stack.extend(p for p in t.actions[aid].pre_ids if cost[p] > 0)
        return sum(t.actions[a].cost for a in plan)

    def _fire(self, aid, base, cost, supporter, pq):
        a = self.task.actions[aid]
        new = base + a.cost
        for f in a.add_ids:
            if new < cost[f]:
                cost[f] = new
                supporter[f] = aid
                heapq.heappush(pq, (new, f))


def _bfs_all(adj: dict, nodes) -> dict:
    """Khoảng cách BFS mọi cặp trên đồ thị có hướng adj (đơn vị = 1 action)."""
    dist = {}
    for src in nodes:
        d = {src: 0}
        q = deque([src])
        while q:
            u = q.popleft()
            for v in adj.get(u, ()):
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        dist[src] = d
    return dist


class RoversHeuristic:
    """Heuristic riêng miền Rovers (IPC 2023) — ADMISSIBLE.

    h(s) = C + S + I + K + D + N, mỗi số hạng là cận dưới số action của MỘT loại action,
    các loại rời nhau nên tổng vẫn là cận dưới (chi phí đơn vị):

      C  communicate_*  : mỗi goal communicated_* chưa đạt cần đúng 1 action communicate riêng
                          (mỗi action communicate chỉ thêm đúng 1 fact goal).
      S  sample_*       : goal đất/đá ở p chưa đạt và CHƯA rover nào có have_*_analysis p
                          -> cần >= 1 sample tại p (mỗi sample chỉ tạo 1 have_*_analysis).
      I  take_image     : goal ảnh (o, m) chưa đạt, chưa rover nào có have_image o m -> >= 1 take_image.
      K  calibrate      : mỗi take_image cần 1 camera đã hiệu chỉnh và XOÁ hiệu chỉnh;
                          mỗi calibrate tạo đúng 1 -> K >= I - (#camera đang calibrated).
      D  drop           : mỗi sample biến 1 store empty -> full; mỗi drop tạo lại 1 empty
                          -> D >= S - (#store đang empty).
      N  navigate       : với từng goal, rover gần nhất làm trọn chuỗi việc của goal đó
                          (đi lấy mẫu / hiệu chỉnh -> chụp -> tới chỗ nhìn thấy lander) cần ít nhất
                          N_g bước navigate (khoảng cách BFS trên đồ thị can_traverse ∧ visible
                          của riêng rover đó). Mẫu/ảnh gắn với rover thu thập nên chính rover đó
                          phải đi gửi -> N >= max_g N_g (lấy MAX, không cộng: 1 chuyến có thể
                          phục vụ nhiều goal).
    Trả INF nếu có goal không rover nào làm được (ngõ cụt thật sự -> vẫn admissible).
    Bỏ qua: tương tác giữa các goal của cùng 1 rover (đi vòng), dung lượng store -> ước lượng thấp
    ở bài nhiều goal (điểm cho phần phân tích lỗi).
    """

    def __init__(self, task: Task):
        st = task.static
        types = task.objects
        self.rovers = [o for o, t in types.items() if t == "rover"]
        wps = [o for o, t in types.items() if t == "waypoint"]
        vis = {(f[1], f[2]) for f in st if f[0] == "visible"}
        lander_wp = {f[2] for f in st if f[0] == "at_lander"}
        self.comm = {x for (x, y) in vis if y in lander_wp}       # chỗ gửi được dữ liệu
        self.soil_eq = {f[1] for f in st if f[0] == "equipped_for_soil_analysis"}
        self.rock_eq = {f[1] for f in st if f[0] == "equipped_for_rock_analysis"}
        img_eq = {f[1] for f in st if f[0] == "equipped_for_imaging"}
        on_board = [(f[1], f[2]) for f in st if f[0] == "on_board"]          # (camera, rover)
        supports = {(f[1], f[2]) for f in st if f[0] == "supports"}         # (camera, mode)
        cal_target = {}
        for f in st:
            if f[0] == "calibration_target":
                cal_target.setdefault(f[1], set()).add(f[2])
        vis_from = {}
        for f in st:
            if f[0] == "visible_from":
                vis_from.setdefault(f[1], set()).add(f[2])
        # khoảng cách riêng từng rover
        self.d = {}
        for r in self.rovers:
            adj = {}
            for f in st:
                if f[0] == "can_traverse" and f[1] == r and (f[2], f[3]) in vis:
                    adj.setdefault(f[2], set()).add(f[3])
            self.d[r] = _bfs_all(adj, wps)
        # dC[r][w] = khoảng cách từ w tới chỗ gửi gần nhất
        self.dC = {r: {w: min((self.d[r][w].get(c, INF) for c in self.comm), default=INF)
                       for w in wps} for r in self.rovers}
        # goal
        self.goals = [task.facts[g] for g in task.goal_ids]
        self.goal_ids = task.goal_ids
        # bảng tiền tính cho ảnh: theo (o, m) -> list (rover, camera, cal[w], uncal[w])
        objectives = {g[1] for g in self.goals if g[0] == "communicated_image_data"}
        self.img_plan = {}
        for (o, m) in {(g[1], g[2]) for g in self.goals if g[0] == "communicated_image_data"}:
            opts = []
            P = vis_from.get(o, set())
            for (i, r) in on_board:
                if r not in img_eq or (i, m) not in supports:
                    continue
                d, dC = self.d[r], self.dC[r]
                via = {p: dC[p] for p in P}
                cal = {s: min((d[s].get(p, INF) + via[p] for p in P), default=INF) for s in wps}
                W = set().union(*(vis_from.get(t, set()) for t in cal_target.get(i, ()))) \
                    if cal_target.get(i) else set()
                uncal = {s: min((d[s].get(w, INF) + cal[w] for w in W), default=INF)
                         for s in wps}
                opts.append((r, i, cal, uncal))
            self.img_plan[(o, m)] = opts
        del objectives

    def __call__(self, task: Task, state: int) -> float:
        at, have_soil, have_rock, have_img, calibrated, empty = {}, {}, {}, {}, set(), 0
        soil_left, rock_left = set(), set()
        for f in task.state_facts(state):
            p = f[0]
            if p == "at" and f[1] in self.d:
                at[f[1]] = f[2]
            elif p == "have_soil_analysis":
                have_soil.setdefault(f[2], set()).add(f[1])
            elif p == "have_rock_analysis":
                have_rock.setdefault(f[2], set()).add(f[1])
            elif p == "have_image":
                have_img.setdefault((f[2], f[3]), set()).add(f[1])
            elif p == "calibrated":
                calibrated.add((f[1], f[2]))
            elif p == "empty":
                empty += 1
            elif p == "at_soil_sample":
                soil_left.add(f[1])
            elif p == "at_rock_sample":
                rock_left.add(f[1])
        C = S = I = 0
        N = 0
        for gid, g in zip(self.goal_ids, self.goals):
            if (state >> gid) & 1:
                continue
            C += 1
            kind = g[0]
            if kind in ("communicated_soil_data", "communicated_rock_data"):
                w = g[1]
                holders = (have_soil if kind == "communicated_soil_data" else have_rock).get(w)
                if holders:
                    n = min(self.dC[r][at[r]] for r in holders)
                else:
                    eq = self.soil_eq if kind == "communicated_soil_data" else self.rock_eq
                    left = soil_left if kind == "communicated_soil_data" else rock_left
                    if w not in left:
                        return INF            # mẫu đã mất, không ai giữ -> ngõ cụt
                    S += 1
                    n = min((self.d[r][at[r]].get(w, INF) + self.dC[r][w]
                             for r in eq if r in at), default=INF)
            else:                                  # ảnh
                o, m = g[1], g[2]
                holders = have_img.get((o, m))
                if holders:
                    n = min(self.dC[r][at[r]] for r in holders)
                else:
                    I += 1
                    n = INF
                    for (r, i, cal, uncal) in self.img_plan.get((o, m), ()):
                        s = at[r]
                        n = min(n, cal[s] if (i, r) in calibrated else uncal[s])
            if n == INF:
                return INF
            N = max(N, n)
        K = max(0, I - len(calibrated))
        D = max(0, S - empty)
        return C + S + I + K + D + N


class RestaurantHeuristic:
    """Heuristic riêng miền robot-nha-hang — ADMISSIBLE.

    h(s) = (số action "việc" còn bắt buộc, đếm theo từng loại action) + N

      PV  phuc-vu   : mỗi món chưa phục vụ cần đúng 1 phuc-vu
      LM  lay-mon   : mỗi món chưa phục vụ và chưa nằm trên khay cần 1 lay-mon
      NO  nhan-order: mỗi món còn chua-goi cần 1 nhan-order
      DK  don-khach : mỗi khách còn đợi ở cửa cần 1 don-khach
      XB  xep-ban   : mỗi khách chưa ngồi cần 1 xep-ban
      DB  don-bat   : mỗi bàn còn bát bẩn cần 1 don-bat
      TB  tra-bat   : mỗi chồng bát bẩn (trên bàn hoặc trên khay) cần 1 tra-bat
      LB  lau-ban   : mỗi bàn chưa sạch cần 1 lau-ban
      N   di        : cận dưới số bước đi (khoảng cách BFS trên đồ thị noi, bỏ qua pin).
                      Mỗi "điểm phải ghé" là một TẬP ô (vd mọi ô sàn kề bàn, vì trên lưới robot
                      phục vụ được từ mọi phía); khoảng cách tới tập = min theo các ô.
                      1 robot  -> max over "chuỗi tập phải ghé" của từng việc, chuỗi tính bằng quy hoạch
                                  động (đường ngắn nhất đi qua lần lượt các tập)
                                  (vd món chưa order: robot -> bàn -> nơi lấy -> bàn);
                      nhiều robot -> max over tập phải ghé của robot gần nhất.
    Mỗi số hạng đếm một loại action khác nhau nên tổng vẫn <= số action còn lại.
    Bỏ qua sạc pin -> ước lượng thấp khi pin ít (điểm để phân tích lỗi), nhưng không quá.
    """

    def __init__(self, task: Task):
        self.task = task
        adj: dict[str, set[str]] = {}
        nodes = set()
        zone, pick = {}, {}
        door, wash = set(), set()
        self.owner = {}
        for f in task.static:
            if f[0] == "noi":
                adj.setdefault(f[1], set()).add(f[2])
                nodes.update(f[1:])
            elif f[0] == "ban-tai":
                zone.setdefault(f[1], set()).add(f[2])
            elif f[0] == "lay-tai":
                pick.setdefault(f[1], set()).add(f[2])
            elif f[0] == "mon-cua":
                self.owner[f[1]] = f[2]
            elif f[0] == "la-cua":
                door.add(f[1])
            elif f[0] == "la-khu-rua":
                wash.add(f[1])
        nodes |= {c for s in zone.values() for c in s} | {c for s in pick.values() for c in s} | door | wash
        self.zone = {b: frozenset(s) for b, s in zone.items()}
        self.pick = {m: frozenset(s) for m, s in pick.items()}
        self.door, self.wash = frozenset(door), frozenset(wash)
        self.dist = _bfs_all(adj, nodes)
        self.n_robot = len({o for o, t in task.objects.items() if t == "robot"})

    def _d(self, a, b):
        return 0 if a == b else self.dist.get(a, {}).get(b, INF)

    def _dset(self, a, S):
        return min((self._d(a, x) for x in S), default=0)

    def __call__(self, task: Task, state: int) -> float:
        at, seated, guiding, on_tray = {}, {}, {}, {}
        waiting, dirty, wiped_wait, clean = set(), set(), set(), set()
        unordered, served, dirty_slots = set(), set(), 0
        for f in task.state_facts(state):
            p = f[0]
            if p == "o":
                at[f[1]] = f[2]
            elif p == "khach-cho":
                waiting.add(f[1])
            elif p == "dang-dan":
                guiding[f[2]] = f[1]
            elif p == "khach-ngoi":
                seated[f[1]] = f[2]
            elif p == "co-bat-ban":
                dirty.add(f[1])
            elif p == "da-don":
                wiped_wait.add(f[1])
            elif p == "ban-sach":
                clean.add(f[1])
            elif p == "chua-goi":
                unordered.add(f[1])
            elif p == "mon-tren":
                on_tray[f[1]] = f[2]
            elif p == "bat-ban-tren":
                dirty_slots += 1
            elif p == "da-phuc-vu":
                served.add(f[1])
        tables = list(self.zone)
        todo = [m for m in self.owner if m not in served]
        work = (len(todo) + sum(1 for m in todo if m not in on_tray)
                + sum(1 for m in todo if m in unordered)
                + len(waiting) + len(waiting) + len(guiding)
                + len(dirty) + len(dirty) + dirty_slots
                + sum(1 for b in tables if b not in clean))

        robots = list(at.values())
        single = self.n_robot == 1
        d, dset = self._d, self._dset
        all_tables = frozenset(c for b in tables for c in self.zone[b])

        def chain(sets):                   # robot -> tập 1 -> tập 2 -> ...  (đường ngắn nhất qua các tập)
            sets = [s for s in sets if s]
            if not sets:
                return 0
            if not single:
                return max(min(dset(r, s) for r in robots) for s in sets)
            cur = {robots[0]: 0}
            for s in sets:
                cur = {x: min(v + d(p, x) for p, v in cur.items()) for x in s}
            return min(cur.values())

        need = [0]
        for m in todo:
            b = seated.get(self.owner[m])
            z = self.zone[b] if b else None
            if m in on_tray:
                need.append(chain([z]))
            elif m in unordered:
                need.append(chain([z, self.pick[m], z]) if z else chain([self.pick[m]]))
            else:
                need.append(chain([self.pick[m], z]))
        for k in waiting:
            need.append(chain([self.door, all_tables]) if single else chain([self.door]))
        for k, r in guiding.items():
            need.append(dset(at[r], all_tables))
        for b in dirty:
            need.append(chain([self.zone[b], self.wash]))
        for b in wiped_wait:
            need.append(chain([self.zone[b]]))
        if dirty_slots:
            need.append(chain([self.wash]))
        n = max(need)
        return INF if n == INF else work + n


def make_heuristic(name: str, task: Task):
    if name == "blind":
        return h_blind
    if name == "goalcount":
        return h_goalcount
    if name in ("hmax", "hadd", "hff"):
        return RelaxedHeuristic(task, {"hmax": "max", "hadd": "add", "hff": "ff"}[name])
    if name == "domain":
        # tự nhận miền: Rovers có predicate tĩnh can_traverse, robot-nha-hang có lay-tai
        if any(f[0] == "can_traverse" for f in task.static):
            return RoversHeuristic(task)
        if any(f[0] == "lay-tai" for f in task.static):
            return RestaurantHeuristic(task)
        raise ValueError("Heuristic riêng miền chỉ có cho Rovers và robot-nha-hang; "
                         "với domain khác dùng hmax / hadd / hff")
    raise ValueError(f"Heuristic không hỗ trợ: {name}")
