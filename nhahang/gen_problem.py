"""Sinh bài toán cho domain robot-nha-hang trên bản đồ LƯỚI Ô VUÔNG.

Bản đồ viết bằng ký tự, mỗi ký tự là đúng một ô (cách làm của Sokoban / VisitAll / Overcooked):

    #  tường            .  sàn (robot đi được)     D  cửa ra vào
    T  bàn ăn           K  bếp                     B  quầy bar
    S  khu rửa bát      C  trạm sạc

Ví dụ (2 bàn):           ##B###
                         D....K
                         #.T.T#
                         #....S
                         ####C#

Chuyển sang PDDL (domain giữ nguyên):
  - mỗi ô sàn '.' là một đối tượng kiểu `cho`, tên theo toạ độ: o-<hàng>-<cột>
  - (noi a b)  : hai ô sàn kề nhau theo 4 hướng (giống `connected` của VisitAll)
  - robot tương tác với vật ở ô KỀ BÊN, nên:
      (ban-tai ban b)   với mọi ô sàn kề bàn b       (phục vụ được từ mọi phía)
      (la-bep c), (la-quay-bar c)  với mọi ô sàn kề bếp K / kề quầy bar B
      (do-an m) hoặc (do-uong m)    loại món: đồ ăn lấy ở bếp, đồ uống lấy ở quầy bar
      (la-cua c), (la-khu-rua c), (la-tram-sac c): ô sàn kề cửa / khu rửa / trạm sạc
Bàn được đánh số ban1, ban2, ... theo thứ tự đọc (trái → phải, trên → dưới).
Bản đồ được ghi lại ở đầu file problem (dòng ';; |') để demo vẽ đúng từng ô.

Ví dụ:
  python nhahang/gen_problem.py --ban 4 --khach 2 --mon 2 --ngan 2 --ban-ban 1 --pin 30 --seed 5
  python nhahang/gen_problem.py --ladder nhahang/problems        (10 bài p01..p10)
"""
import argparse
import math
import random

LEGEND = "# tuong  . san  D cua  T ban  K bep  B quay bar  S khu rua  C tram sac"


def make_map(n_ban: int) -> list[str]:
    """Nhà hàng chữ nhật: cửa bên trái, bếp bên phải, quầy bar trên tường, khu rửa và trạm sạc ở góc phải dưới.
    Bàn xếp thành 1 hoặc 2 hàng, giữa các bàn và các hàng luôn có lối đi."""
    rows = 1 if n_ban <= 3 else 2
    per_row = math.ceil(n_ban / rows)
    W, H = 2 * per_row + 3, 3 + 2 * rows
    g = [["." for _ in range(W)] for _ in range(H)]
    for c in range(W):
        g[0][c] = g[H - 1][c] = "#"
    for r in range(H):
        g[r][0] = g[r][W - 1] = "#"
    g[1][0], g[1][W - 1] = "D", "K"                    # cửa / bếp trên lối đi đầu tiên
    g[0][2] = "B"                                      # quầy bar trên tường trên
    g[H - 2][W - 1], g[H - 1][W - 3] = "S", "C"        # khu rửa, trạm sạc
    placed = 0
    for i in range(rows):
        for j in range(per_row):
            if placed < n_ban:
                g[2 + 2 * i][2 + 2 * j] = "T"
                placed += 1
    return ["".join(r) for r in g]


def cells(grid):
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            yield r, c, ch


def gen(ban, khach, mon, ngan, ban_ban, pin, robot, do_uong, seed, name=None, grid=None):
    assert ban >= khach, "cần số bàn >= số nhóm khách"
    assert ban_ban <= ban
    rnd = random.Random(seed)
    grid = grid or make_map(ban)
    H, W = len(grid), len(grid[0])
    cell = lambda r, c: f"o-{r}-{c}"
    floor = [(r, c) for r, c, ch in cells(grid) if ch == "."]
    fset = set(floor)
    near = lambda r, c: [(r + dr, c + dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (r + dr, c + dc) in fset]
    things = {}
    for r, c, ch in cells(grid):
        if ch in "TKBSCD":
            things.setdefault(ch, []).append((r, c))
    tables = things.get("T", [])
    assert len(tables) == ban, "bản đồ phải có đúng số bàn"
    bans = [f"ban{i}" for i in range(1, ban + 1)]
    adj_of = lambda ch: sorted({cell(*p) for t in things.get(ch, []) for p in near(*t)})

    robots = [f"robot{i}" for i in range(1, robot + 1)]
    ngans = {r: [f"ngan{i}-{j}" for j in range(1, ngan + 1)] for i, r in enumerate(robots, 1)}
    khachs = [f"khach{i}" for i in range(1, khach + 1)]
    levels = [f"l{i}" for i in range(pin + 1)]
    # robot xuất phát cạnh bếp, mỗi robot một ô riêng (ô gần bếp nhất còn trống)
    kr, kc = things["K"][0]
    start = adj_of("K") + [cell(*p) for p in sorted(floor, key=lambda p: (abs(p[0] - kr) + abs(p[1] - kc), p))
                           if cell(*p) not in adj_of("K")]
    occupied = set(start[:robot])

    init, mons = [], []
    init += [f"(trong {cell(r, c)})" for r, c in floor if cell(r, c) not in occupied]   # ô không có robot
    for r, c in floor:
        for p in near(r, c):
            init.append(f"(noi {cell(r, c)} {cell(*p)})")
    init += [f"(la-cua {x})" for x in adj_of("D")]
    init += [f"(la-bep {x})" for x in adj_of("K")]
    init += [f"(la-quay-bar {x})" for x in adj_of("B")]
    init += [f"(la-khu-rua {x})" for x in adj_of("S")]
    init += [f"(la-tram-sac {x})" for x in adj_of("C")]
    for lo, hi in zip(levels, levels[1:]):
        init.append(f"(giam {hi} {lo})")
    init.append(f"(pin-day {levels[-1]})")
    for i, rb in enumerate(robots):
        init += [f"(o {rb} {start[i]})", f"(pin {rb} {levels[-1]})", f"(ranh-tay {rb})"]
        for n in ngans[rb]:
            init += [f"(ngan-cua {n} {rb})", f"(ngan-trong {n})"]
    dirty = set(rnd.sample(bans, ban_ban))
    for b, (r, c) in zip(bans, tables):
        init += [f"(ban-tai {b} {cell(*p)})" for p in near(r, c)]
        init.append(f"(ban-trong {b})")
        init.append(f"(co-bat-ban {b})" if b in dirty else f"(ban-sach {b})")
    for k in khachs:
        init.append(f"(khach-cho {k})")
        for j in range(1, mon + 1):
            m = f"mon-{k}-{j}"
            mons.append(m)
            src = "B" if rnd.random() < do_uong and things.get("B") else "K"
            init += [f"(mon-cua {m} {k})", f"(chua-goi {m})", f"({'do-uong' if src == 'B' else 'do-an'} {m})"]

    goal = ([f"(da-phuc-vu {m})" for m in mons] + [f"(ban-sach {b})" for b in bans]
            + [f"(ngan-trong {n})" for rb in robots for n in ngans[rb]])
    name = name or f"nh-b{ban}-kh{khach}-m{mon}-n{ngan}-bb{ban_ban}-p{pin}-r{robot}-s{seed}"
    ind = "\n         "
    header = f";; ban do {H}x{W} (moi ky tu la mot o): {LEGEND}\n" + "".join(f";; | {line}\n" for line in grid)
    return f"""{header}(define (problem {name})
  (:domain robot-nha-hang)
  (:objects {' '.join(robots)} - robot
            {' '.join(cell(*p) for p in floor)} - cho
            {' '.join(bans)} - ban
            {' '.join(khachs)} - khach
            {' '.join(mons)} - mon
            {' '.join(n for rb in robots for n in ngans[rb])} - ngan
            {' '.join(levels)} - muc-pin)
  (:init {ind.join(init)})
  (:goal (and {ind.join(goal)})))
"""


# 10 bài tăng dần: (ban, khach, mon/khach, ngan, ban_ban, pin, robot)
LADDER = [
    (1, 1, 1, 1, 0, 30, 1),
    (2, 1, 2, 1, 0, 30, 1),
    (2, 1, 2, 2, 1, 30, 1),
    (3, 2, 1, 2, 1, 30, 1),
    (3, 2, 2, 2, 1, 30, 1),
    (4, 2, 2, 2, 2, 16, 1),
    (4, 3, 2, 3, 2, 40, 1),
    (5, 3, 2, 3, 3, 20, 1),
    (6, 4, 2, 2, 3, 40, 2),
    (6, 4, 3, 3, 3, 24, 2),
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--ladder", metavar="THU_MUC", help="sinh 10 bài p01..p10 vào thư mục này")
    for k, v in dict(ban=2, khach=1, mon=1, ngan=1, pin=30, robot=1, seed=1).items():
        ap.add_argument(f"--{k}", type=int, default=v)
    ap.add_argument("--ban-ban", type=int, default=0, help="số bàn còn bát bẩn ban đầu")
    ap.add_argument("--do-uong", type=float, default=0.3, help="tỉ lệ món lấy ở quầy bar")
    a = ap.parse_args()
    if a.ladder:
        import os
        os.makedirs(a.ladder, exist_ok=True)
        for i, (b, kh, m, n, bb, p, r) in enumerate(LADDER, 1):
            with open(os.path.join(a.ladder, f"p{i:02d}.pddl"), "w", encoding="utf-8") as f:
                f.write(gen(b, kh, m, n, bb, p, r, a.do_uong, seed=i, name=f"nha-hang-p{i:02d}"))
        print(f"Đã sinh {len(LADDER)} bài vào {a.ladder}")
    else:
        print(gen(a.ban, a.khach, a.mon, a.ngan, a.ban_ban, a.pin, a.robot, a.do_uong, a.seed), end="")
