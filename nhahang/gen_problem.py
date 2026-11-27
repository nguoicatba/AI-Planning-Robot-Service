"""Sinh bài toán cho domain robot-nha-hang.

Bản đồ (hành lang thẳng):  cua - kv1 - kv2 - ... - kvN - bep - khu-rua
                                  |                      |
                              quay-bar                tram-sac
Bàn rải ngẫu nhiên (theo seed) vào các khu kv*. Mọi khách đợi ở cửa,
một số bàn còn bát bẩn của lượt khách trước. Robot xuất phát ở bếp, pin đầy.
Goal: mọi món đã phục vụ, mọi bàn sạch, mọi ngăn khay trống.

Ví dụ:
  python gen_problem.py --khu 3 --ban 3 --khach 2 --mon 2 --ngan 2 --ban-ban 1 --pin 20 --seed 5
"""
import argparse
import random


def gen(khu, ban, khach, mon, ngan, ban_ban, pin, robot, do_uong, seed, name=None):
    assert ban >= khach, "cần số bàn >= số nhóm khách"
    assert ban_ban <= ban
    rnd = random.Random(seed)
    kv = [f"kv{i}" for i in range(1, khu + 1)]
    cho = ["cua", *kv, "bep", "khu-rua", "quay-bar", "tram-sac"]
    duong = list(zip(["cua", *kv], [*kv, "bep"])) + [("bep", "khu-rua"), ("kv1", "quay-bar"),
                                                    ("bep", "tram-sac")]
    robots = [f"robot{i}" for i in range(1, robot + 1)]
    ngans = {r: [f"ngan{i}-{j}" for j in range(1, ngan + 1)] for i, r in enumerate(robots, 1)}
    bans = [f"ban{i}" for i in range(1, ban + 1)]
    khachs = [f"khach{i}" for i in range(1, khach + 1)]
    levels = [f"l{i}" for i in range(pin + 1)]

    init, mons = [], []
    for a, b in duong:
        init += [f"(noi {a} {b})", f"(noi {b} {a})"]
    init += ["(la-cua cua)", "(la-khu-rua khu-rua)", "(la-tram-sac tram-sac)"]
    for lo, hi in zip(levels, levels[1:]):
        init.append(f"(giam {hi} {lo})")
    init.append(f"(pin-day {levels[-1]})")
    for r in robots:
        init += [f"(o {r} bep)", f"(pin {r} {levels[-1]})", f"(ranh-tay {r})"]
        for n in ngans[r]:
            init += [f"(ngan-cua {n} {r})", f"(ngan-trong {n})"]
    ban_ban_set = set(rnd.sample(bans, ban_ban))
    for b in bans:
        init += [f"(ban-tai {b} {rnd.choice(kv)})", f"(ban-trong {b})"]
        init.append(f"(co-bat-ban {b})" if b in ban_ban_set else f"(ban-sach {b})")
    for k in khachs:
        init.append(f"(khach-cho {k})")
        for j in range(1, mon + 1):
            m = f"mon-{k}-{j}"
            mons.append(m)
            noi_lay = "quay-bar" if rnd.random() < do_uong else "bep"
            init += [f"(mon-cua {m} {k})", f"(lay-tai {m} {noi_lay})", f"(chua-goi {m})"]

    goal = ([f"(da-phuc-vu {m})" for m in mons] + [f"(ban-sach {b})" for b in bans]
            + [f"(ngan-trong {n})" for r in robots for n in ngans[r]])
    name = name or f"nh-k{khu}-b{ban}-kh{khach}-m{mon}-n{ngan}-bb{ban_ban}-p{pin}-r{robot}-s{seed}"
    ind = "\n         "
    return f"""(define (problem {name})
  (:domain robot-nha-hang)
  (:objects {' '.join(robots)} - robot
            {' '.join(cho)} - cho
            {' '.join(bans)} - ban
            {' '.join(khachs)} - khach
            {' '.join(mons)} - mon
            {' '.join(n for r in robots for n in ngans[r])} - ngan
            {' '.join(levels)} - muc-pin)
  (:init {ind.join(init)})
  (:goal (and {ind.join(goal)})))
"""


# 10 bài tăng dần: (khu, ban, khach, mon/khach, ngan, ban_ban, pin, robot)
LADDER = [
    (1, 1, 1, 1, 1, 0, 20, 1),
    (2, 2, 1, 2, 1, 0, 20, 1),
    (2, 2, 1, 2, 2, 1, 20, 1),
    (3, 3, 2, 1, 2, 1, 20, 1),
    (3, 3, 2, 2, 2, 1, 20, 1),
    (4, 4, 2, 2, 2, 2, 12, 1),
    (4, 4, 3, 2, 3, 2, 20, 1),
    (5, 5, 3, 2, 3, 3, 14, 1),
    (5, 6, 4, 2, 2, 3, 20, 2),
    (6, 6, 4, 3, 3, 3, 16, 2),
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--ladder", metavar="THU_MUC", help="sinh 10 bài p01..p10 vào thư mục này")
    for k, v in dict(khu=2, ban=2, khach=1, mon=1, ngan=1, pin=20, robot=1, seed=1).items():
        ap.add_argument(f"--{k}", type=int, default=v)
    ap.add_argument("--ban-ban", type=int, default=0, help="số bàn còn bát bẩn ban đầu")
    ap.add_argument("--do-uong", type=float, default=0.3, help="tỉ lệ món lấy ở quầy bar")
    a = ap.parse_args()
    if a.ladder:
        import os
        os.makedirs(a.ladder, exist_ok=True)
        for i, (k, b, kh, m, n, bb, p, r) in enumerate(LADDER, 1):
            with open(os.path.join(a.ladder, f"p{i:02d}.pddl"), "w", encoding="utf-8") as f:
                f.write(gen(k, b, kh, m, n, bb, p, r, a.do_uong, seed=i, name=f"nha-hang-p{i:02d}"))
        print(f"Đã sinh {len(LADDER)} bài vào {a.ladder}")
    else:
        print(gen(a.khu, a.ban, a.khach, a.mon, a.ngan, a.ban_ban, a.pin, a.robot,
                  a.do_uong, a.seed), end="")
