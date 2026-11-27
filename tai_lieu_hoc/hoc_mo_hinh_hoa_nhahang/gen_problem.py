"""Sinh problem cho domain robot-nha-hang (ban 3 hanh dong).
Ban do: bep - kv1 - kv2 - ... - kvN (hanh lang thang), ban dat ngau nhien o cac kv.
Vi du: python gen_problem.py --khu 3 --ban 2 --mon 3 --seed 1 > p01.pddl
"""
import argparse, random

def gen(khu, ban, mon, seed):
    rnd = random.Random(seed)
    cho = ["bep"] + [f"kv{i}" for i in range(1, khu + 1)]
    bans = [f"ban{i}" for i in range(1, ban + 1)]
    mons = [f"mon{i}" for i in range(1, mon + 1)]
    init = ["(o robot1 bep)", "(tay-trong robot1)"]
    for a, b in zip(cho, cho[1:]):                      # duong 2 chieu
        init += [f"(noi {a} {b})", f"(noi {b} {a})"]
    for b in bans:
        init.append(f"(ban-tai {b} {rnd.choice(cho[1:])})")
    for m in mons:
        init += [f"(mon-o {m} bep)", f"(mon-cua {m} {rnd.choice(bans)})"]
    goal = " ".join(f"(da-phuc-vu {m})" for m in mons)
    return f"""(define (problem nha-hang-k{khu}-b{ban}-m{mon}-s{seed})
  (:domain robot-nha-hang)
  (:objects robot1 - robot
            {' '.join(cho)} - cho
            {' '.join(mons)} - mon
            {' '.join(bans)} - ban)
  (:init {chr(10).join('         ' + x if i else x for i, x in enumerate(init))})
  (:goal (and {goal})))
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--khu", type=int, default=2)
    ap.add_argument("--ban", type=int, default=2)
    ap.add_argument("--mon", type=int, default=2)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    print(gen(a.khu, a.ban, a.mon, a.seed), end="")
