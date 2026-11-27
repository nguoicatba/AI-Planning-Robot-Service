"""Giao diện demo Đề tài 6 — Planner PDDL tự cài trên domain Rovers (IPC 2023).

Chạy:  streamlit run demo_app.py      (hoặc double-click demo.bat trên Windows)

3 tab:
  1. Giải & mô phỏng : chọn bài + thuật toán -> chạy -> xem robot đi từng bước trên bản đồ
  2. So sánh thuật toán: chạy nhiều cấu hình trên cùng 1 bài, bảng + biểu đồ số nút / độ dài
  3. Kết quả thực nghiệm: bảng và biểu đồ từ results/report (sau khi chạy run_all.bat)
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from planner.grounding import ground  # noqa: E402
from planner.heuristics import make_heuristic  # noqa: E402
from planner.pddl_parser import parse_domain, parse_problem  # noqa: E402
from planner.plan import solve  # noqa: E402

DOMAIN = ROOT / "domain" / "domain.pddl"
PROB_DIR = ROOT / "problems"

CONFIGS = {
    "BFS (tối ưu, không heuristic)": ("bfs", "hff", 1.0),
    "A* + h_max (tối ưu)": ("astar", "hmax", 1.0),
    "A* + heuristic riêng miền (tối ưu)": ("astar", "domain", 1.0),
    "A* + h_FF": ("astar", "hff", 1.0),
    "Weighted A* (w=2) + h_FF": ("wastar", "hff", 2.0),
    "GBFS + h_FF": ("gbfs", "hff", 1.0),
    "GBFS + heuristic riêng miền": ("gbfs", "domain", 1.0),
}
ROVER_COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4", "#46f0f0", "#f032e6"]

st.set_page_config(page_title="Đề 6 — PDDL Planner Demo", page_icon="🤖", layout="wide")


# ------------------------------------------------------------------ dữ liệu
def list_problems():
    probs = sorted(PROB_DIR.glob("[em][0-9]*.pddl"))
    small = sorted((ROOT / "tests" / "data").glob("rovers_easy_*.pddl"))
    return {p.stem: p for p in probs} | {f"nhỏ-{p.stem[-3:]}": p for p in small}


@st.cache_resource(show_spinner=False)
def load_task(path: str):
    dom = parse_domain(str(DOMAIN))
    prob = parse_problem(path)
    return dom, prob, ground(dom, prob)


@st.cache_data(show_spinner=False)
def problem_info(path: str):
    _, prob, task = load_task(path)
    c = defaultdict(int)
    for _, t in prob.objects:
        c[t] += 1
    return {"rover": c["rover"], "waypoint": c["waypoint"], "camera": c["camera"],
            "objective": c["objective"], "goal": len(prob.goal),
            "fact (sau grounding)": len(task.facts), "action (sau grounding)": len(task.actions)}


@st.cache_data(show_spinner=False, max_entries=64)
def run_planner(path: str, search: str, h: str, w: float, timeout: float):
    return solve(str(DOMAIN), path, search, h, w, timeout)


def simulate(task, plan):
    """Trả về danh sách tập fact sau mỗi bước (bước 0 = trạng thái đầu)."""
    by_name = {a.name: i for i, a in enumerate(task.actions)}
    s = task.init
    states = [set(task.state_facts(s))]
    for step in plan:
        s = task.apply(s, by_name[step])
        states.append(set(task.state_facts(s)))
    return states


# ------------------------------------------------------------------ vẽ bản đồ
@st.cache_data(show_spinner=False)
def layout(path: str):
    _, _, task = load_task(path)
    G = nx.Graph()
    wps = sorted(o for o, t in task.objects.items() if t == "waypoint")
    G.add_nodes_from(wps)
    vis = {(f[1], f[2]) for f in task.static if f[0] == "visible"}
    for f in task.static:
        if f[0] == "can_traverse" and (f[2], f[3]) in vis:
            G.add_edge(f[2], f[3])
    pos = nx.kamada_kawai_layout(G) if G.number_of_edges() else nx.circular_layout(G)
    return {k: tuple(v) for k, v in pos.items()}, sorted(G.edges())


def draw_map(path, facts, last_action=None):
    _, _, task = load_task(path)
    pos, edges = layout(path)
    st_ = task.static
    lander = [f[2] for f in st_ if f[0] == "at_lander"]
    comm = {f[1] for f in st_ if f[0] == "visible" and f[2] in lander}
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    for a, b in edges:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#cccccc", lw=1.2, zorder=1)
    for w, (x, y) in pos.items():
        ring = "#2b8a3e" if w in comm else "#555555"
        ax.scatter(x, y, s=520, c="white", edgecolors=ring, linewidths=2.2 if w in comm else 1.2, zorder=2)
        ax.text(x, y, w.replace("waypoint", "w"), ha="center", va="center", fontsize=8, zorder=3)
    for w in lander:
        ax.scatter(pos[w][0], pos[w][1] + 0.11, marker="*", s=380, c="gold", edgecolors="k", zorder=4)
    for f in facts:
        if f[0] == "at_soil_sample":
            ax.scatter(pos[f[1]][0] - 0.07, pos[f[1]][1] - 0.08, marker="s", s=70, c="#8b5a2b", zorder=4)
        elif f[0] == "at_rock_sample":
            ax.scatter(pos[f[1]][0] + 0.07, pos[f[1]][1] - 0.08, marker="^", s=80, c="#7f7f7f", zorder=4)
    rovers = sorted(o for o, t in task.objects.items() if t == "rover")
    here = defaultdict(list)
    for f in facts:
        if f[0] == "at" and f[1] in rovers:
            here[f[2]].append(f[1])
    for w, rs in here.items():
        for k, r in enumerate(rs):
            ang = 2 * math.pi * k / max(len(rs), 1)
            x, y = pos[w][0] + 0.09 * math.cos(ang), pos[w][1] + 0.09 * math.sin(ang)
            col = ROVER_COLORS[rovers.index(r) % len(ROVER_COLORS)]
            ax.scatter(x, y, s=230, c=col, edgecolors="k", zorder=5)
            ax.text(x, y, r.replace("rover", "R"), ha="center", va="center", fontsize=7,
                    color="white", weight="bold", zorder=6)
    if last_action and last_action.startswith("navigate"):
        _, r, a, b = last_action.split()
        ax.annotate("", xy=pos[b], xytext=pos[a],
                    arrowprops=dict(arrowstyle="->", lw=2.5,
                                    color=ROVER_COLORS[rovers.index(r) % len(ROVER_COLORS)]), zorder=4)
    ax.set_title("★ lander   ◯ xanh = chỗ gửi được dữ liệu   ■ mẫu đất   ▲ mẫu đá   ● rover", fontsize=9)
    ax.axis("off")
    fig.tight_layout()
    return fig


def goal_table(task, facts):
    rows = []
    for g in task.goal_ids:
        f = task.facts[g]
        name = {"communicated_soil_data": "Gửi dữ liệu ĐẤT", "communicated_rock_data": "Gửi dữ liệu ĐÁ",
                "communicated_image_data": "Gửi ẢNH"}.get(f[0], f[0])
        rows.append({"": "✅" if f in facts else "⬜", "mục tiêu": name, "tham số": " ".join(f[1:])})
    return pd.DataFrame(rows)


def rover_table(task, facts):
    rovers = sorted(o for o, t in task.objects.items() if t == "rover")
    store_of = {f[1]: f[2] for f in task.static if f[0] == "store_of"}
    rows = []
    for r in rovers:
        at = next((f[2] for f in facts if f[0] == "at" and f[1] == r), "?")
        data = [f"đất@{f[2]}" for f in facts if f[0] == "have_soil_analysis" and f[1] == r]
        data += [f"đá@{f[2]}" for f in facts if f[0] == "have_rock_analysis" and f[1] == r]
        data += [f"ảnh {f[2]}/{f[3]}" for f in facts if f[0] == "have_image" and f[1] == r]
        cal = [f[1] for f in facts if f[0] == "calibrated" and f[2] == r]
        store = [s for s, rv in store_of.items() if rv == r]
        full = any(("full", s) in facts for s in store)
        rows.append({"rover": r, "vị trí": at, "kho": "đầy" if full else "trống",
                     "camera đã hiệu chỉnh": ", ".join(cal) or "—", "dữ liệu đang giữ": ", ".join(data) or "—"})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ giao diện
st.title("🤖 Đề tài 6 — Lập kế hoạch tự động bằng PDDL (Rovers, IPC 2023)")
st.caption("Planner tự cài đặt: parser → grounding → BFS / A* / WA* / GBFS + heuristic → kiểm chứng kế hoạch")

probs = list_problems()
with st.sidebar:
    st.header("Thiết lập")
    pname = st.selectbox("Bài toán", list(probs), index=list(probs).index("e09") if "e09" in probs else 0,
                         help="e03…e30: bộ chính (easy) · m01…m05: mở rộng (medium) · nhỏ-*: bài rất nhỏ")
    ppath = str(probs[pname])
    info = problem_info(ppath)
    st.dataframe(pd.DataFrame([info]).T.rename(columns={0: pname}), width="stretch")
    timeout = st.slider("Giới hạn thời gian (giây)", 5, 120, 30)
    st.markdown("**Gợi ý demo:** `e09` (6 bước), `e03` (so tối ưu: 248 nút vs 643 nghìn), "
                "`e15` (heuristic = đúng tối ưu), `m05` + GBFS riêng miền (bài lớn).")

tab1, tab2, tab3 = st.tabs(["① Giải & mô phỏng", "② So sánh thuật toán", "③ Kết quả thực nghiệm"])

# ---------------------------------------------------------------- tab 1
with tab1:
    c1, c2 = st.columns([2, 1])
    cfg = c1.selectbox("Thuật toán", list(CONFIGS), index=2)
    run = c2.button("▶ Chạy planner", type="primary", width="stretch")
    if run:
        search, h, w = CONFIGS[cfg]
        with st.spinner(f"Đang tìm kế hoạch ({cfg})…"):
            st.session_state["res"] = (pname, cfg, run_planner(ppath, search, h, w, float(timeout)))
        st.session_state["step"] = 0
    if "res" in st.session_state and st.session_state["res"][0] == pname:
        _, cfg_used, r = st.session_state["res"]
        m = st.columns(6)
        m[0].metric("Trạng thái", r["status"])
        m[1].metric("Độ dài kế hoạch", r["plan_length"] if r["plan_length"] is not None else "—")
        m[2].metric("Số nút mở rộng", f"{r['expanded']:,}".replace(",", "."))
        m[3].metric("Thời gian (s)", r["total_time"])
        m[4].metric("h(trạng thái đầu)", "—" if r["h_init"] is None else r["h_init"])
        m[5].metric("Kế hoạch hợp lệ", "✅" if r["valid"] else "❌")
        st.caption(f"Cấu hình: {cfg_used} · grounding {r['ground_time']} s · tìm kiếm {r['search_time']} s · "
                   f"{r['n_facts']} fact, {r['n_actions']} action")
        if r["status"] == "solved":
            _, _, task = load_task(ppath)
            states = simulate(task, r["plan"])
            n = len(r["plan"])
            step = st.slider("Bước", 0, n, key="step")
            last = r["plan"][step - 1] if step > 0 else None
            left, right = st.columns([3, 2])
            with left:
                st.pyplot(draw_map(ppath, states[step], last), clear_figure=True)
            with right:
                st.markdown(f"**Bước {step}/{n}:** " + (f"`({last})`" if last else "_trạng thái ban đầu_"))
                st.markdown("**Mục tiêu**")
                st.dataframe(goal_table(task, states[step]), hide_index=True, width="stretch")
                st.markdown("**Các rover**")
                st.dataframe(rover_table(task, states[step]), hide_index=True, width="stretch")
            with st.expander("Toàn bộ kế hoạch"):
                st.code("\n".join(f"{i:3d}. ({a})" for i, a in enumerate(r["plan"], 1)), language="lisp")
                st.download_button("Tải kế hoạch (định dạng IPC, kiểm được bằng VAL)",
                                   "\n".join(f"({a})" for a in r["plan"]) + "\n", file_name=f"{pname}.plan")
        else:
            st.warning("Không tìm được kế hoạch trong giới hạn. Đây là ca cho phần phân tích lỗi: "
                       "thử heuristic mạnh hơn hoặc thuật toán không tối ưu (WA*, GBFS).")
    else:
        st.info("Chọn bài toán và thuật toán rồi bấm **▶ Chạy planner**.")

# ---------------------------------------------------------------- tab 2
with tab2:
    chosen = st.multiselect("Các cấu hình cần so sánh", list(CONFIGS),
                            default=["BFS (tối ưu, không heuristic)", "A* + h_max (tối ưu)",
                                     "A* + heuristic riêng miền (tối ưu)", "GBFS + h_FF"])
    if st.button("▶ Chạy so sánh", type="primary"):
        rows, bar = [], st.progress(0.0)
        for i, name in enumerate(chosen):
            s, h, w = CONFIGS[name]
            r = run_planner(ppath, s, h, w, float(timeout))
            rows.append({"cấu hình": name, "trạng thái": r["status"], "độ dài": r["plan_length"],
                         "số nút mở rộng": r["expanded"], "thời gian (s)": r["total_time"],
                         "h(s0)": r["h_init"], "hợp lệ": r["valid"]})
            bar.progress((i + 1) / max(len(chosen), 1))
        st.session_state["cmp"] = (pname, pd.DataFrame(rows))
    if "cmp" in st.session_state and st.session_state["cmp"][0] == pname:
        df = st.session_state["cmp"][1]
        st.dataframe(df, hide_index=True, width="stretch")
        ok = df[df["trạng thái"] == "solved"]
        if len(ok):
            g1, g2 = st.columns(2)
            fig, ax = plt.subplots(figsize=(6, 3.4))
            ax.barh(ok["cấu hình"], ok["số nút mở rộng"].clip(lower=1), color="#4363d8")
            ax.set_xscale("log"); ax.set_xlabel("Số nút mở rộng (log)")
            fig.tight_layout(); g1.pyplot(fig, clear_figure=True)
            fig, ax = plt.subplots(figsize=(6, 3.4))
            ax.barh(ok["cấu hình"], ok["độ dài"], color="#f58231")
            best = ok["độ dài"].min(); ax.axvline(best, ls="--", c="k", lw=1)
            ax.set_xlabel("Độ dài kế hoạch (vạch đứt = ngắn nhất)")
            fig.tight_layout(); g2.pyplot(fig, clear_figure=True)
        st.caption("Cấu hình tối ưu (BFS, A* + h_max, A* + riêng miền) phải cho cùng độ dài; "
                   "heuristic tốt thể hiện ở số nút mở rộng ít hơn.")

# ---------------------------------------------------------------- tab 3
with tab3:
    rep = ROOT / "results" / "report"
    if (rep / "report.md").exists():
        imgs = [p for p in ["coverage.png", "expanded.png", "time.png"] if (rep / p).exists()]
        for p in imgs:
            st.image(str(rep / p), width="stretch")
        with st.expander("Báo cáo đầy đủ (report.md)"):
            st.markdown((rep / "report.md").read_text(encoding="utf-8"))
    else:
        st.info("Chưa có kết quả. Chạy `run_all.bat` để sinh results/report.")
