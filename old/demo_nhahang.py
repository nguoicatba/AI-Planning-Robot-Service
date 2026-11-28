"""Demo Đề tài 6 — Robot phục vụ nhà hàng (domain tự thiết kế `robot-nha-hang`).

Chạy:  streamlit run demo_nhahang.py      (hoặc double-click demo.bat)

4 tab:
  1. Mô phỏng     : chạy planner rồi xem robot làm từng bước trên sơ đồ dạng lưới
  2. So sánh      : nhiều thuật toán trên cùng một bài
  3. Phá domain   : cố ý làm sai domain (N1–N4) để xem lỗi mô hình hiện ra thế nào
  4. Kết quả      : biểu đồ và báo cáo trong results/report_nhahang
"""
from __future__ import annotations

import base64
import html
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eval.model_error_experiment import NH_MUTATIONS  # noqa: E402
from planner.grounding import ground  # noqa: E402
from planner.pddl_parser import parse_domain, parse_problem  # noqa: E402
from planner.plan import solve  # noqa: E402
from planner.validate import validate_plan  # noqa: E402

DOMAIN = ROOT / "nhahang" / "domain.pddl"
PROB_DIR = ROOT / "nhahang" / "problems"

CONFIGS = {
    "A* + heuristic riêng miền (tối ưu)": ("astar", "domain", 1.0),
    "BFS (tối ưu, không heuristic)": ("bfs", "hff", 1.0),
    "A* + h_max (tối ưu)": ("astar", "hmax", 1.0),
    "A* + h_FF": ("astar", "hff", 1.0),
    "Weighted A* (w=2) + h_FF": ("wastar", "hff", 2.0),
    "GBFS + h_FF": ("gbfs", "hff", 1.0),
    "GBFS + heuristic riêng miền": ("gbfs", "domain", 1.0),
}
PLACES = {"cua": ("door", "Cửa"), "bep": ("kitchen", "Bếp"), "quay-bar": ("bar", "Quầy bar"),
          "khu-rua": ("sink", "Khu rửa"), "tram-sac": ("charger", "Trạm sạc")}
ICON_DIR = ROOT / "assets" / "icons"
ROBOT_COLORS = ["#1c7ed6", "#e8590c", "#2f9e44", "#ae3ec9"]

CSS = """
<style>
.grid{display:grid;gap:8px;margin:4px 0 8px}
.cell{border-radius:10px;padding:6px 8px;min-height:86px;font-size:13px;color:#212529;
      background:#f1f3f5;border:2px solid #dee2e6}
.cell.none{background:transparent;border:none}
.cell.zone{background:#fff9db;border-color:#ffe066}
.cell.dining{background:#ffffff;border:2px dashed #ced4da}
.cell.hl{border:3px solid #d6336c;box-shadow:0 0 0 3px #fcc2d7}
.cell.from{border:3px dashed #d6336c}
.ttl{display:flex;align-items:center;font-weight:700;font-size:12.5px;color:#343a40;margin-bottom:5px}
.rb{display:inline-flex;align-items:center;color:#fff;border-radius:14px;padding:2px 9px 2px 4px;font-weight:700;margin:2px}
.rb img{background:#fff;border-radius:50%;padding:1px}
.gs{display:inline-flex;align-items:center;background:#fff3bf;border:1px solid #ffd43b;border-radius:12px;padding:1px 7px 1px 2px;margin:2px;font-size:12px}
.tb{display:flex;align-items:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border-radius:8px;padding:2px 7px 2px 3px;margin:3px 0;font-size:12px;border:1px solid #adb5bd}
.tb.hl{outline:3px solid #d6336c}
.card{border:1px solid #dee2e6;border-radius:10px;padding:8px 10px;margin-bottom:8px;color:#212529;background:#fff}
.bar{height:8px;background:#e9ecef;border-radius:4px;overflow:hidden;margin:2px 0 6px}
.bar>div{height:100%}
.slot{display:inline-flex;align-items:center;border:1px solid #adb5bd;border-radius:8px;
      padding:2px 6px 2px 2px;margin:2px;font-size:12px;background:#f8f9fa}
.legend span{margin-right:14px;font-size:12px}
</style>
"""

st.set_page_config(page_title="Đề 6 — Robot nhà hàng", page_icon="🍽️", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _svg(name: str, color: str | None = None) -> str:
    """Đọc icon SVG trong assets/icons, trả về data URI (robot đổi màu thân theo `color`)."""
    f = ICON_DIR / f"{name}.svg"
    if not f.exists():
        return ""
    svg = f.read_text(encoding="utf-8")
    if color:
        svg = svg.replace("#1c7ed6", color)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()


def icon(name: str, size: int = 22, color: str | None = None, title: str = "") -> str:
    uri = _svg(name, color)
    if not uri:
        return ""
    return (f'<img src="{uri}" width="{size}" height="{size}" title="{html.escape(title)}" '
            f'style="vertical-align:middle;margin-right:3px">')


# ============================================================ dữ liệu
def list_problems():
    return {p.stem: p for p in sorted(PROB_DIR.glob("p[0-9]*.pddl"))}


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
    return {"Robot": c["robot"], "Bàn": c["ban"], "Khách": c["khach"], "Món": c["mon"],
            "Ngăn khay": c["ngan"], "Mục tiêu": len(prob.goal),
            "Fact": len(task.facts), "Action (ground)": len(task.actions)}


@st.cache_data(show_spinner=False, max_entries=64)
def run_planner(path: str, search: str, h: str, w: float, timeout: float):
    return solve(str(DOMAIN), path, search, h, w, timeout)


@st.cache_data(show_spinner=False, max_entries=16)
def simulate(path: str, plan: tuple):
    """Danh sách tập fact sau mỗi bước (bước 0 = trạng thái đầu)."""
    _, _, task = load_task(path)
    by_name = {a.name: i for i, a in enumerate(task.actions)}
    s = task.init
    out = [frozenset(task.state_facts(s))]
    for step in plan:
        s = task.apply(s, by_name[step])
        out.append(frozenset(task.state_facts(s)))
    return out


def lvl(x: str) -> int:
    return int(x[1:])


def describe(action: str) -> str:
    """Câu tiếng Việt cho một hành động đã ground."""
    n, *a = action.split()
    return {
        "di": lambda: f"{a[0]} đi {a[1]} → {a[2]}  (pin {lvl(a[3])} → {lvl(a[4])})",
        "don-khach": lambda: f"{a[0]} đón {a[1]} ở cửa",
        "xep-ban": lambda: f"{a[0]} xếp {a[1]} vào {a[2]}",
        "nhan-order": lambda: f"{a[0]} nhận order {a[1]} của {a[2]}",
        "lay-mon": lambda: f"{a[0]} lấy {a[1]} lên {a[2]} ở {a[3]}",
        "phuc-vu": lambda: f"{a[0]} phục vụ {a[1]} cho {a[3]} tại {a[4]}",
        "don-bat": lambda: f"{a[0]} dọn bát ở {a[1]} lên {a[2]}",
        "tra-bat": lambda: f"{a[0]} trả bát từ {a[1]} ở khu rửa",
        "lau-ban": lambda: f"{a[0]} lau {a[1]}",
        "sac-pin": lambda: f"{a[0]} sạc pin  ({lvl(a[2])} → {lvl(a[3])})",
    }.get(n, lambda: action)()


def action_place(action: str):
    """Ô trên lưới nơi hành động xảy ra (robot đứng ở đó sau hành động)."""
    n, *a = action.split()
    idx = {"di": 2, "don-khach": 2, "xep-ban": 3, "nhan-order": 4, "lay-mon": 3,
           "phuc-vu": 5, "don-bat": 3, "tra-bat": 2, "lau-ban": 2, "sac-pin": 1}.get(n)
    return a[idx] if idx is not None and idx < len(a) else None


def action_table(action: str):
    """Bàn liên quan tới hành động (để tô viền), nếu có."""
    n, *a = action.split()
    idx = {"xep-ban": 2, "nhan-order": 3, "phuc-vu": 4, "don-bat": 1, "lau-ban": 1}.get(n)
    return a[idx] if idx is not None else None


# ============================================================ lưới nhà hàng
def grid_html(task, facts, last=None) -> str:
    """Sơ đồ 3 hàng: hàng trên = quầy bar / trạm sạc, hàng giữa = lối đi, hàng dưới = bàn / khu rửa."""
    objs, stat = task.objects, task.static
    places = {o for o, t in objs.items() if t == "cho"}
    kvs = sorted((p for p in places if p.startswith("kv")), key=lambda s: int(s[2:]))
    cols = (["cua"] if "cua" in places else []) + kvs + (["bep"] if "bep" in places else [])
    ncol = len(cols)
    col_of = {p: i for i, p in enumerate(cols)}
    layout = {(1, i): p for i, p in enumerate(cols)}
    if "quay-bar" in places:
        layout[(0, col_of.get("kv1", 0))] = "quay-bar"
    if "tram-sac" in places:
        layout[(0, ncol - 1)] = "tram-sac"
    if "khu-rua" in places:
        layout[(2, ncol - 1)] = "khu-rua"
    for p in places - set(layout.values()):          # chỗ lạ (nếu có) xếp thêm ở hàng trên
        free = next(i for i in range(ncol) if (0, i) not in layout)
        layout[(0, free)] = p

    robots = sorted(o for o, t in objs.items() if t == "robot")
    rcol = {r: ROBOT_COLORS[i % len(ROBOT_COLORS)] for i, r in enumerate(robots)}
    here = defaultdict(list)
    for f in facts:
        if f[0] == "o":
            here[f[2]].append(f[1])
    leading = {f[1]: f[2] for f in facts if f[0] == "dang-dan"}
    seated = {f[2]: f[1] for f in facts if f[0] == "khach-ngoi"}
    mon_of = defaultdict(list)
    for f in stat:
        if f[0] == "mon-cua":
            mon_of[f[2]].append(f[1])
    tables_at = defaultdict(list)
    for f in stat:
        if f[0] == "ban-tai":
            tables_at[f[2]].append(f[1])

    hl_place = action_place(last) if last else None
    from_place = last.split()[2] if last and last.startswith("di ") else None
    hl_table = action_table(last) if last else None

    def robots_html(p):
        out = ""
        for r in here.get(p, []):
            g = icon("guest", 18) + html.escape(leading[r]) if r in leading else ""
            out += (f'<span class="rb" style="background:{rcol[r]}">{icon("robot", 24, rcol[r])}'
                    f'{html.escape(r)}</span>' + (f'<span class="gs">↳ {g}</span>' if g else ""))
        return out

    def table_chip(b):
        if ("co-bat-ban", b) in facts:
            bg, txt = "#ffc9c9", "bát bẩn"
        elif ("da-don", b) in facts:
            bg, txt = "#ffd8a8", "chưa lau"
        elif b in seated:
            k = seated[b]
            done = sum(("da-phuc-vu", m) in facts for m in mon_of[k])
            bg, txt = "#fff3bf", f"{k} · {done}/{len(mon_of[k])} món"
        else:
            bg, txt = "#d3f9d8", "sạch, trống"
        cls = "tb hl" if b == hl_table else "tb"
        guest = icon("guest", 16) if b in seated else ""
        return (f'<span class="{cls}" style="background:{bg}">{icon("table", 20)}<b>{html.escape(b)}</b>'
                f'&nbsp;{guest}{html.escape(txt)}</span>')

    cells = []
    for r in range(3):
        for c in range(ncol):
            p = layout.get((r, c))
            if p is None and r == 2 and c < len(cols) and cols[c].startswith("kv"):
                kv = cols[c]
                chips = "".join(table_chip(b) for b in tables_at.get(kv, []))
                cls = "cell dining" + (" hl" if hl_table in tables_at.get(kv, []) else "")
                cells.append(f'<div class="{cls}"><div class="ttl">{icon("table", 20)}Bàn khu {kv[2:]}</div>{chips}</div>')
                continue
            if p is None:
                cells.append('<div class="cell none"></div>')
                continue
            ic, name = PLACES.get(p, ("corridor", f"Khu {p[2:]}" if p.startswith("kv") else p))
            cls = "cell" + (" zone" if p in PLACES else "")
            if p == hl_place:
                cls += " hl"
            elif p == from_place:
                cls += " from"
            body = robots_html(p)
            if p == "cua":
                body += "".join(f'<span class="gs">{icon("guest", 18)}{html.escape(f[1])}</span>'
                                for f in sorted(facts) if f[0] == "khach-cho")
            cells.append(f'<div class="{cls}"><div class="ttl">{icon(ic, 26)}{html.escape(name)}</div>{body}</div>')
    return f'<div class="grid" style="grid-template-columns:repeat({ncol},minmax(96px,1fr))">{"".join(cells)}</div>'


def robot_cards(task, facts) -> str:
    objs, stat = task.objects, task.static
    robots = sorted(o for o, t in objs.items() if t == "robot")
    full = max((lvl(f[1]) for f in stat if f[0] == "pin-day"), default=20)
    out = ""
    for i, r in enumerate(robots):
        col = ROBOT_COLORS[i % len(ROBOT_COLORS)]
        at = next((f[2] for f in facts if f[0] == "o" and f[1] == r), "?")
        pin = next((lvl(f[2]) for f in facts if f[0] == "pin" and f[1] == r), 0)
        pct = 100 * pin / full if full else 0
        pcol = "#2f9e44" if pct > 40 else "#f59f00" if pct > 15 else "#e03131"
        slots = sorted(f[1] for f in stat if f[0] == "ngan-cua" and f[2] == r)
        tray = ""
        for n in slots:
            m = next((f[1] for f in facts if f[0] == "mon-tren" and f[2] == n), None)
            if m:
                tray += f'<span class="slot" title="{html.escape(m)}">{icon("dish", 20)}{html.escape(m.replace("mon-", ""))}</span>'
            elif ("bat-ban-tren", n) in facts:
                tray += f'<span class="slot">{icon("dirty", 20)}bát bẩn</span>'
            else:
                tray += f'<span class="slot">{icon("empty", 20)}trống</span>'
        out += (f'<div class="card"><span class="rb" style="background:{col}">{icon("robot", 24, col)}'
                f'{html.escape(r)}</span> ở <b>{html.escape(at)}</b><br>{icon("charger", 16)}pin {pin}/{full}'
                f'<div class="bar"><div style="width:{pct:.0f}%;background:{pcol}"></div></div>'
                f'Khay: {tray}</div>')
    return out


def order_table(task, facts):
    owner = {f[1]: f[2] for f in task.static if f[0] == "mon-cua"}
    where = {f[1]: f[2] for f in task.static if f[0] == "lay-tai"}
    rows = []
    for m in sorted(owner):
        if ("da-phuc-vu", m) in facts:
            s = "✅ đã phục vụ"
        elif any(f[0] == "mon-tren" and f[1] == m for f in facts):
            s = "🍲 trên khay"
        elif ("da-goi", m) in facts:
            s = f"👨‍🍳 đã gọi, lấy ở {where.get(m, '?')}"
        else:
            s = "⬜ chưa gọi"
        rows.append({"Món": m, "Khách": owner[m], "Trạng thái": s})
    return pd.DataFrame(rows)


# ============================================================ điều khiển phát lại
def _goto(i):
    st.session_state.cur = i


def _move(d, n):
    st.session_state.cur = max(0, min(n, st.session_state.cur + d))


def _slider_changed():
    st.session_state.cur = st.session_state.sl
    st.session_state.playing = False


def _toggle_play(n):
    if st.session_state.cur >= n:
        st.session_state.cur = 0
    st.session_state.playing = not st.session_state.playing


for k, v in {"cur": 0, "playing": False}.items():
    st.session_state.setdefault(k, v)


# ============================================================ giao diện
st.title("🍽️ Robot phục vụ nhà hàng")
st.caption("Domain tự thiết kế `robot-nha-hang` (10 hành động) · planner tự cài: grounding → "
           "BFS / A* / WA* / GBFS + heuristic → kiểm chứng kế hoạch")

probs = list_problems()
with st.sidebar:
    st.header("Bài toán")
    pname = st.selectbox("Chọn bài", list(probs), index=min(2, len(probs) - 1),
                         help="p01 nhỏ nhất → p10 lớn nhất (2 robot, 12 món)")
    ppath = str(probs[pname])
    info = problem_info(ppath)
    st.dataframe(pd.DataFrame(info.items(), columns=["", pname]), hide_index=True, width="stretch")
    timeout = st.slider("Giới hạn thời gian (giây)", 5, 120, 30)
    st.markdown("**Gợi ý:** `p01` dễ theo dõi · `p03` có bàn bẩn · `p06` pin ít · "
                "`p09` 2 robot (dùng GBFS + h_FF)")

tab1, tab2, tab3, tab4 = st.tabs([":material/smart_toy: Mô phỏng", ":material/compare_arrows: So sánh thuật toán",
                                  ":material/bug_report: Phá domain", ":material/bar_chart: Kết quả"])

# ------------------------------------------------------------ tab 1
with tab1:
    c1, c2 = st.columns([3, 1])
    cfg = c1.selectbox("Thuật toán", list(CONFIGS))
    if c2.button("Chạy planner", icon=":material/play_circle:", type="primary", width="stretch"):
        s, h, w = CONFIGS[cfg]
        with st.spinner(f"Đang tìm kế hoạch ({cfg})…"):
            st.session_state.res = (pname, cfg, run_planner(ppath, s, h, w, float(timeout)))
        st.session_state.cur = 0
        st.session_state.playing = False

    res = st.session_state.get("res")
    if not res or res[0] != pname:
        st.info("Chọn thuật toán rồi bấm **▶ Chạy planner**.")
    else:
        _, cfg_used, r = res
        m = st.columns(5)
        m[0].metric("Trạng thái", r["status"])
        m[1].metric("Độ dài kế hoạch", r["plan_length"] if r["plan_length"] is not None else "—")
        m[2].metric("Số nút mở rộng", f"{r['expanded']:,}".replace(",", "."))
        m[3].metric("Thời gian (s)", r["total_time"])
        m[4].metric("Hợp lệ", "✅" if r["valid"] else "❌")

        if r["status"] != "solved":
            st.warning("Không tìm được kế hoạch trong giới hạn. Thử GBFS + h_FF hoặc tăng thời gian.")
        else:
            _, _, task = load_task(ppath)
            plan = tuple(r["plan"])
            states = simulate(ppath, plan)
            n = len(plan)
            st.session_state.cur = min(st.session_state.cur, n)
            cur = st.session_state.cur

            b = st.columns([1, 1, 1.4, 1, 1, 3])
            b[0].button("", icon=":material/first_page:", on_click=_goto, args=(0,), help="Về đầu", width="stretch")
            b[1].button("", icon=":material/chevron_left:", on_click=_move, args=(-1, n), help="Lùi 1 bước", width="stretch")
            b[2].button("Dừng" if st.session_state.playing else "Phát",
                        icon=":material/pause:" if st.session_state.playing else ":material/play_arrow:",
                        on_click=_toggle_play,
                        args=(n,), type="primary", width="stretch")
            b[3].button("", icon=":material/chevron_right:", on_click=_move, args=(1, n), help="Tiến 1 bước", width="stretch")
            b[4].button("", icon=":material/last_page:", on_click=_goto, args=(n,), help="Về cuối", width="stretch")
            speed = b[5].select_slider("Tốc độ", [0.2, 0.5, 1.0, 1.5], value=0.5,
                                       format_func=lambda v: f"{v} giây/bước", label_visibility="collapsed")
            st.session_state.sl = cur
            st.slider("Bước", 0, n, key="sl", on_change=_slider_changed)

            last = plan[cur - 1] if cur > 0 else None
            facts = states[cur]
            st.markdown(f"#### Bước {cur}/{n}: " + (describe(last) if last else "trạng thái ban đầu"))

            left, right = st.columns([3, 1.3])
            with left:
                st.markdown(grid_html(task, facts, last), unsafe_allow_html=True)
                st.markdown('<div class="legend">'
                            '<span>🟩 bàn sạch, trống</span><span>🟨 có khách</span>'
                            '<span>🟥 còn bát bẩn</span><span>🟧 đã dọn, chưa lau</span>'
                            f'<span>{icon("dish", 16)}món trên khay</span><span>{icon("dirty", 16)}bát bẩn trên khay</span>'
                            '<span>viền hồng = nơi vừa hành động</span></div>', unsafe_allow_html=True)
            with right:
                done = sum(task.facts[g] in facts for g in task.goal_ids)
                st.markdown(f"**Mục tiêu đạt: {done}/{len(task.goal_ids)}**")
                st.progress(done / max(len(task.goal_ids), 1))
                st.markdown(robot_cards(task, facts), unsafe_allow_html=True)

            t1, t2 = st.columns(2)
            with t1:
                st.markdown("**Món / order**")
                st.dataframe(order_table(task, facts), hide_index=True, width="stretch", height=230)
            with t2:
                st.markdown("**Nhật ký**")
                log = pd.DataFrame({"#": range(1, cur + 1), "Hành động": [describe(a) for a in plan[:cur]]})
                st.dataframe(log.iloc[::-1], hide_index=True, width="stretch", height=230)

            with st.expander("Kế hoạch PDDL đầy đủ"):
                st.code("\n".join(f"{i:3d}. ({a})" for i, a in enumerate(plan, 1)), language="lisp")
                st.download_button("Tải kế hoạch (định dạng IPC)", "\n".join(f"({a})" for a in plan) + "\n",
                                   file_name=f"{pname}.plan")

            if st.session_state.playing:
                if cur < n:
                    time.sleep(speed)
                    st.session_state.cur = cur + 1
                    st.rerun()
                else:
                    st.session_state.playing = False

# ------------------------------------------------------------ tab 2
with tab2:
    chosen = st.multiselect("Các cấu hình cần so sánh", list(CONFIGS),
                            default=["BFS (tối ưu, không heuristic)", "A* + h_max (tối ưu)",
                                     "A* + heuristic riêng miền (tối ưu)", "GBFS + h_FF"])
    if st.button("Chạy so sánh", icon=":material/play_circle:", type="primary"):
        rows, bar = [], st.progress(0.0)
        for i, name in enumerate(chosen):
            s, h, w = CONFIGS[name]
            r = run_planner(ppath, s, h, w, float(timeout))
            rows.append({"Cấu hình": name, "Trạng thái": r["status"], "Độ dài": r["plan_length"],
                         "Nút mở rộng": r["expanded"], "Thời gian (s)": r["total_time"], "Hợp lệ": r["valid"]})
            bar.progress((i + 1) / max(len(chosen), 1))
        st.session_state.cmp = (pname, pd.DataFrame(rows))
    cmp = st.session_state.get("cmp")
    if cmp and cmp[0] == pname:
        df = cmp[1]
        st.dataframe(df, hide_index=True, width="stretch")
        ok = df[df["Trạng thái"] == "solved"]
        if len(ok):
            g1, g2 = st.columns(2)
            fig, ax = plt.subplots(figsize=(6, 3.2))
            ax.barh(ok["Cấu hình"], ok["Nút mở rộng"].clip(lower=1), color="#1c7ed6")
            ax.set_xscale("log")
            ax.set_xlabel("Số nút mở rộng (thang log)")
            fig.tight_layout()
            g1.pyplot(fig, clear_figure=True)
            fig, ax = plt.subplots(figsize=(6, 3.2))
            ax.barh(ok["Cấu hình"], ok["Độ dài"], color="#e8590c")
            ax.axvline(ok["Độ dài"].min(), ls="--", c="k", lw=1)
            ax.set_xlabel("Độ dài kế hoạch (vạch đứt = ngắn nhất)")
            fig.tight_layout()
            g2.pyplot(fig, clear_figure=True)
        st.caption("Các cấu hình tối ưu phải cho cùng độ dài; heuristic tốt thể hiện ở số nút ít hơn.")

# ------------------------------------------------------------ tab 3
with tab3:
    st.markdown("Cố ý làm sai domain, chạy BFS trên **domain sai**, rồi kiểm chứng kế hoạch bằng "
                "**domain gốc** (đóng vai thế giới thật).")
    c1, c2 = st.columns([3, 1])
    mname = c1.selectbox("Lỗi cố ý", list(NH_MUTATIONS))
    mprob = c2.selectbox("Bài thử", ["p02", "p03", "p04", "p05"], index=1)
    if st.button("Chạy trên domain sai", icon=":material/play_circle:", type="primary"):
        old, new = NH_MUTATIONS[mname]
        with tempfile.NamedTemporaryFile("w", suffix=".pddl", delete=False, encoding="utf-8") as f:
            f.write(DOMAIN.read_text(encoding="utf-8").replace(old, new))
            bad = f.name
        pp = str(PROB_DIR / f"{mprob}.pddl")
        with st.spinner("Đang chạy…"):
            ref = run_planner(pp, "astar", "domain", 1.0, 60.0)
            r = solve(bad, pp, "bfs", timeout=60)
        Path(bad).unlink(missing_ok=True)
        c = st.columns(3)
        c[0].metric("Độ dài đúng (domain gốc)", ref["plan_length"])
        c[1].metric("Trạng thái (domain sai)", r["status"])
        c[2].metric("Độ dài (domain sai)", r["plan_length"] if r["plan_length"] is not None else "—")
        if r["status"] == "solved":
            ok, msg = validate_plan(parse_domain(str(DOMAIN)), parse_problem(pp), r["plan"])
            if ok:
                st.info("Kế hoạch vẫn **hợp lệ** ở thế giới thật → lỗi **tiềm ẩn**, vài bài thử không đủ để phát hiện.")
            else:
                st.error(f"Kế hoạch **SAI** ở thế giới thật: {msg}")
        else:
            st.error(f"Planner báo `{r['status']}` trên bài vốn có nghiệm → dấu hiệu lỗi mô hình.")
        with st.expander("Đoạn PDDL bị sửa"):
            st.code(f"- {old}\n+ {new}", language="diff")

# ------------------------------------------------------------ tab 4
with tab4:
    rep = ROOT / "results" / "report_nhahang"
    if (rep / "report.md").exists():
        for p in ["coverage.png", "expanded.png", "time.png"]:
            if (rep / p).exists():
                st.image(str(rep / p), width="stretch")
        with st.expander("Báo cáo đầy đủ (report.md)"):
            st.markdown((rep / "report.md").read_text(encoding="utf-8"))
        me = ROOT / "results" / "model_error_nhahang" / "report.md"
        if me.exists():
            with st.expander("Thí nghiệm lỗi mô hình (N1–N4)"):
                st.markdown(me.read_text(encoding="utf-8"))
    else:
        st.info("Chưa có kết quả. Chạy `run_all.bat` để sinh results/report_nhahang.")
