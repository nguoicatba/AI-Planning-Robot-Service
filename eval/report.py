"""Tổng hợp results.csv -> bảng Markdown + biểu đồ cho báo cáo.

  python eval/report.py                       # đọc results/results.csv
  python eval/report.py --csv results/x.csv --out results/report
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def problem_sizes(names):
    """Số rover / waypoint / objective / goal / fact / action ground của từng bài."""
    from collections import Counter
    from planner.grounding import ground
    from planner.pddl_parser import parse_domain, parse_problem
    rows = {}
    for n in names:
        nh = ROOT / "nhahang" / "problems" / f"{n}.pddl"
        if n.startswith("p") and nh.exists():   # domain tự thiết kế robot-nha-hang
            f, dpath = nh, ROOT / "nhahang" / "domain.pddl"
        elif n.startswith("b"):        # bộ Barman
            f, dpath = ROOT / "benchmarks" / "barman" / f"{n}.pddl", ROOT / "benchmarks" / "barman" / "domain.pddl"
        else:
            f, dpath = ROOT / "problems" / f"{n}.pddl", ROOT / "domain" / "domain.pddl"
        if not f.exists():
            continue
        dom = parse_domain(str(dpath))
        P = parse_problem(str(f))
        c = Counter(t for _, t in P.objects)
        T = ground(dom, P)
        if dpath.parent.name == "nhahang":
            rows[n] = {"robot": c["robot"], "bàn": c["ban"], "khách": c["khach"], "món": c["mon"],
                       "ngăn": c["ngan"], "goal": len(P.goal), "fact": len(T.facts),
                       "action ground": len(T.actions)}
        elif n.startswith("b"):
            rows[n] = {"shot": c["shot"], "cocktail": c["cocktail"], "ingredient": c["ingredient"],
                       "goal": len(P.goal), "fact": len(T.facts), "action ground": len(T.actions)}
        else:
            rows[n] = {"rover": c["rover"], "waypoint": c["waypoint"], "objective": c["objective"],
                       "goal": len(P.goal), "fact": len(T.facts), "action ground": len(T.actions)}
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(ROOT / "results" / "results.csv"))
    ap.add_argument("--out", default=str(ROOT / "results" / "report"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(a.csv)
    for c in ["plan_length", "expanded", "generated", "total_time", "search_time"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # trung bình qua các lần lặp
    g = (df.groupby(["planner", "problem"])
           .agg(status=("status", "first"), valid=("valid", "first"),
                plan_length=("plan_length", "mean"), expanded=("expanded", "mean"),
                total_time=("total_time", "mean"))
           .reset_index())
    g["solved_ok"] = (g["status"] == "solved") & (g["valid"].astype(str) == "True")

    meta = problem_sizes(sorted(g["problem"].unique()))
    solvable = [p for p in sorted(g["problem"].unique()) if not p.startswith("u")]

    # ---- bảng 1: coverage
    cov = (g[g["problem"].isin(solvable)].groupby("planner")["solved_ok"]
             .agg(["sum", "count"]))
    cov["coverage_%"] = (100 * cov["sum"] / cov["count"]).round(1)
    cov = cov.rename(columns={"sum": "solved", "count": "problems"}).sort_values(
        "coverage_%", ascending=False)

    # ---- bảng 2,3,4: pivot theo problem
    piv = lambda col: g.pivot(index="problem", columns="planner", values=col)
    t_time, t_len, t_exp = piv("total_time").round(3), piv("plan_length"), piv("expanded")
    status = g.pivot(index="problem", columns="planner", values="status")
    t_time = t_time.where(status == "solved", status)
    t_len = t_len.where(status == "solved", "-")
    t_exp = t_exp.where(status == "solved", "-")

    # ---- bảng 5: chất lượng plan so với độ dài tốt nhất tìm được
    best = g[g["solved_ok"]].groupby("problem")["plan_length"].min()
    g["quality"] = g.apply(lambda r: best.get(r["problem"]) / r["plan_length"]
                           if r["solved_ok"] and r["plan_length"] else None, axis=1)
    qual = g.groupby("planner")["quality"].mean().round(3).sort_values(ascending=False)

    # ---- bảng 1b: coverage trên BỘ CHÍNH 10 bài (e03..e30, IPC 2023 testing/easy)
    #      — đúng yêu cầu "tỷ lệ giải thành công trên 10 bài toán"
    first10 = ([p for p in solvable if p.startswith("e")] or solvable)[:10]
    cov10 = (g[g["problem"].isin(first10)].groupby("planner")["solved_ok"].agg(["sum", "count"]))
    cov10["coverage_%"] = (100 * cov10["sum"] / cov10["count"]).round(1)
    cov10 = cov10.rename(columns={"sum": "solved", "count": "problems"}).sort_values(
        "coverage_%", ascending=False)

    # ---- bảng 6: so với baseline (Fast Downward) trên từng bài
    base_rows = []
    baselines = [b for b in ("fd_lmcut", "fd_lama") if b in set(g["planner"])]
    for b in baselines:
        bsub = g[(g["planner"] == b) & g["solved_ok"]].set_index("problem")
        for planner in sorted(set(g["planner"]) - {"fd_lmcut", "fd_lama"}):
            sub = g[(g["planner"] == planner) & g["solved_ok"]].set_index("problem")
            common = sorted(set(sub.index) & set(bsub.index))
            if not common:
                continue
            dlen = (sub.loc[common, "plan_length"] - bsub.loc[common, "plan_length"])
            tratio = (sub.loc[common, "total_time"] / bsub.loc[common, "total_time"].clip(lower=1e-3))
            base_rows.append({"planner": planner, "baseline": b, "bài chung": len(common),
                              "Δ độ dài TB (bước)": round(dlen.mean(), 2),
                              "số bài dài hơn baseline": int((dlen > 0).sum()),
                              "thời gian / baseline (median)": round(tratio.median(), 2)})
    base_tbl = pd.DataFrame(base_rows)

    # ---- bảng 7: bài thất bại + nguyên nhân nghi ngờ (cần rà lại bằng tay)
    best_exp = g[g["solved_ok"]].groupby("problem")["expanded"].min()
    optimal = {"bfs", "astar_blind", "astar_hmax", "astar_domain", "fd_lmcut"}
    solved_by = g[g["solved_ok"]].groupby("problem")["planner"].apply(set).to_dict()
    fail_rows = []
    for _, r in g[~g["solved_ok"]].iterrows():
        p, st = r["problem"], str(r["status"])
        if p.startswith("u"):
            if st == "unsolvable":
                continue                      # đúng: bài vô nghiệm có chủ đích
            cause = "không chứng minh được vô nghiệm trong thời gian cho phép"
        elif st == "unsolvable":
            cause = "MÔ HÌNH PDDL / PARSER SAI (bài IPC luôn có nghiệm, planner lại báo vô nghiệm)"
        elif st == "solved" and str(r["valid"]) != "True":
            cause = "kế hoạch không hợp lệ: lỗi mô hình/grounding"
        elif st in ("timeout", "node_limit"):
            who = solved_by.get(p, set())
            if not who:
                cause = "không gian trạng thái quá lớn (không planner nào giải được)"
            elif r["planner"] in optimal and not (who & optimal):
                cause = "không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được)"
            else:
                cause = "thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)"
        else:
            cause = f"lỗi chạy ({st})"
        fail_rows.append({"bài": p, "planner": r["planner"], "trạng thái": st,
                          "số nút đã mở": r["expanded"], "nguyên nhân nghi ngờ": cause})
    fail_tbl = pd.DataFrame(fail_rows)

    md = ["# Kết quả thực nghiệm\n"]
    if meta:
        md += ["## Bộ bài toán (Rovers IPC 2023: e*/m* · Barman IPC 2011: b* · nhà hàng tự thiết kế: p*)\n",
               pd.DataFrame(meta).T.to_markdown(), "\n"]
    md += [f"## Coverage trên 10 bài đầu ({first10[0]}–{first10[-1]}) — yêu cầu \"tỷ lệ giải trên 10 bài\"\n", cov10.to_markdown(), "\n",
           f"## Coverage trên toàn bộ {len(solvable)} bài, plan hợp lệ\n", cov.to_markdown(), "\n",
           "## Thời gian tổng (s) — ô chữ = trạng thái thất bại\n", t_time.to_markdown(), "\n",
           "## Độ dài plan\n", t_len.to_markdown(), "\n",
           "## Số node mở rộng\n", t_exp.to_markdown(), "\n",
           "## Chất lượng plan (độ dài tốt nhất / độ dài planner, 1.0 = tốt nhất)\n",
           qual.to_frame("quality").to_markdown(), "\n"]
    md += ["## So sánh với baseline Fast Downward\n",
           (base_tbl.to_markdown(index=False) if len(base_tbl) else
            "_Chưa có kết quả Fast Downward: đặt `FD_MODE=docker` (hoặc `local`) rồi chạy lại runner._"),
           "\n", "Δ độ dài > 0 = kế hoạch dài hơn baseline; so với `fd_lmcut` (tối ưu) thì Δ = 0 "
           "nghĩa là planner tự cài cũng ra kế hoạch tối ưu.\n",
           "## Bài thất bại và nguyên nhân nghi ngờ (tự động, cần rà lại bằng tay)\n",
           (fail_tbl.to_markdown(index=False) if len(fail_tbl) else "_Không có lần chạy thất bại._"), "\n"]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")

    # ---- biểu đồ
    order = solvable
    for col, fname, ylabel in [("total_time", "time.png", "Thời gian (s, log)"),
                               ("expanded", "expanded.png", "Số node mở rộng (log)")]:
        fig, ax = plt.subplots(figsize=(9, 5))
        for planner, sub in g[g["solved_ok"]].groupby("planner"):
            sub = sub.set_index("problem").reindex(order)
            ax.plot(order, sub[col], marker="o", label=planner)
        ax.set_yscale("log")
        ax.set_xlabel("Bài toán (độ khó tăng dần)")
        ax.set_ylabel(ylabel)
        ax.grid(alpha=.3)
        ax.legend(fontsize=8, ncol=2)
        fig.tight_layout()
        fig.savefig(out / fname, dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    cov["coverage_%"].plot.barh(ax=ax)
    ax.set_xlabel("Coverage (%)")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(out / "coverage.png", dpi=150)
    plt.close(fig)

    print((out / "report.md").read_text(encoding="utf-8"))
    print(f"\nĐã ghi bảng + biểu đồ vào {out}")


if __name__ == "__main__":
    main()
