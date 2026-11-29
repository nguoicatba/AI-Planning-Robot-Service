"""Thí nghiệm "mô hình hoá PDDL sai" (nhóm nguyên nhân thứ 3 trong phần phân tích lỗi của đề).

Cố tình làm sai domain Rovers theo 3 kiểu lỗi mô hình hoá hay gặp, chạy planner trên domain SAI, rồi kiểm chứng
kế hoạch bằng domain GỐC (đóng vai "thế giới thật"). Mục tiêu: cho thấy triệu chứng của từng loại lỗi và cách phát hiện.

  M1 quên hiệu ứng xoá  : take_image không còn (not (calibrated ?i ?r))  -> kế hoạch ngắn bất thường, sai ở thế giới thật
  M2 thiếu tiền điều kiện: communicate_* bỏ (visible ?x ?y)              -> trên các bài thử KHÔNG lộ triệu chứng (kế hoạch
                                                                           tình cờ vẫn đúng) => lỗi tiềm ẩn, vài bài test không đủ
  M3 thiếu tiền điều kiện: navigate bỏ (visible ?y ?z)                   -> KHÔNG có triệu chứng: trong mọi bài IPC 2023,
                                                                           can_traverse luôn kèm visible (điều kiện thừa)
  M4 quên hiệu ứng thêm  : take_image không còn (have_image ?r ?o ?m)    -> planner báo VÔ NGHIỆM trên bài IPC (luôn có nghiệm)

Với domain nhà hàng tự thiết kế (--bench nhahang):
  N1 quên hiệu ứng xoá  : lay-do-an/lay-do-uong không xoá (ngan-trong ?n)        -> một ngăn chở nhiều món, kế hoạch ngắn bất thường
  N2 thiếu tiền điều kiện: xep-ban bỏ (ban-sach ?b)                -> có thể xếp khách vào bàn bẩn
  N3 thiếu predicate     : nhan-order không dùng chua-goi           -> lỗi thật gặp khi thiết kế: order lại cùng một món
  N4 quên hiệu ứng thêm  : lau-ban không tạo (ban-sach ?b)          -> vô nghiệm khi có bàn bẩn

Chạy: python eval/model_error_experiment.py                 -> results/model_error/report.md
      python eval/model_error_experiment.py --bench nhahang -> results/model_error_nhahang/report.md
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from planner.pddl_parser import parse_domain, parse_problem  # noqa: E402
from planner.plan import solve  # noqa: E402
from planner.validate import validate_plan  # noqa: E402

DOMAIN = ROOT / "domain" / "domain.pddl"
MUTATIONS = {
    "M1 quên hiệu ứng xoá (take_image không làm mất hiệu chỉnh)":
        ("(not (calibrated ?i ?r))", ""),
    "M2 thiếu tiền điều kiện (communicate bỏ visible tới lander)":
        ("\n    (visible ?x ?y))", ")"),
    "M3 thiếu tiền điều kiện (navigate bỏ visible)":
        ("(can_traverse ?x ?y ?z)\n    (at ?x ?y)\n    (visible ?y ?z))", "(can_traverse ?x ?y ?z)\n    (at ?x ?y))"),
    "M4 quên hiệu ứng thêm (take_image không tạo have_image)":
        ("(have_image ?r ?o ?m)\n    (not (calibrated", "(not (calibrated"),
}
PROBLEMS = ["e03", "e06", "e09", "data/rovers_easy_p02"]   # p02: chỉ 2/4 điểm nhìn thấy lander

NH_DOMAIN = ROOT / "nhahang" / "domain.pddl"
NH_MUTATIONS = {
    "N1 quên hiệu ứng xoá (lay-do-an, lay-do-uong không chiếm ngăn)":
        ("(and (mon-tren ?m ?n) (not (ngan-trong ?n)) (not (da-goi ?m)))", "(and (mon-tren ?m ?n) (not (da-goi ?m)))"),
    "N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach)":
        ("(ban-trong ?b) (ban-sach ?b))", "(ban-trong ?b))"),
    "N3 thiếu predicate chua-goi (order lại được)":
        ("\n                       (chua-goi ?m))\n    :effect (and (da-goi ?m) (not (chua-goi ?m))))",
         ")\n    :effect (da-goi ?m))"),
    "N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach)":
        ("(and (ban-sach ?b) (not (da-don ?b)))", "(not (da-don ?b))"),
}
NH_PROBLEMS = ["p02", "p03", "p04", "p05"]


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="rovers", choices=["rovers", "nhahang"])
    a = ap.parse_args()
    nh = a.bench == "nhahang"
    domain = NH_DOMAIN if nh else DOMAIN
    mutations = NH_MUTATIONS if nh else MUTATIONS
    problems = NH_PROBLEMS if nh else PROBLEMS
    original = domain.read_text(encoding="utf-8")
    dom_ok = parse_domain(str(domain))
    rows = []
    for name, (old, new) in mutations.items():
        assert old in original, f"không tìm thấy đoạn cần sửa cho {name}"
        with tempfile.NamedTemporaryFile("w", suffix=".pddl", delete=False, encoding="utf-8") as f:
            f.write(original.replace(old, new))       # sửa mọi chỗ khớp (M2: cả 3 hành động communicate)
            bad = f.name
        for p in problems:
            if nh:
                prob = str(ROOT / "nhahang" / "problems" / f"{p}.pddl")
            else:
                prob = str(ROOT / ("tests" if p.startswith("data/") else "problems") / f"{p}.pddl")
            ref = solve(str(domain), prob, "astar", "domain", timeout=60)
            r = solve(bad, prob, "bfs", timeout=60)
            if r["status"] == "solved":
                ok, msg = validate_plan(dom_ok, parse_problem(prob), r["plan"])
                verdict = "hợp lệ ở thế giới thật" if ok else f"SAI ở thế giới thật — {msg}"
            else:
                verdict = f"planner báo `{r['status']}` (bài gốc luôn có nghiệm)"
            rows.append((name, p, ref["plan_length"], r["status"], r["plan_length"], verdict))
            print(name[:2], p, ref["plan_length"], r["status"], r["plan_length"], verdict[:90])
    out = ROOT / "results" / ("model_error_nhahang" if nh else "model_error")
    out.mkdir(parents=True, exist_ok=True)
    md = ["# Thí nghiệm mô hình hoá PDDL sai\n",
          "Planner chạy BFS trên domain SAI; kế hoạch được kiểm chứng bằng domain GỐC.\n",
          "| Lỗi | Bài | Độ dài đúng (domain gốc) | Trạng thái (domain sai) | Độ dài (domain sai) | Kết luận |",
          "|---|---|---|---|---|---|"]
    md += [f"| {a} | {b} | {c} | {d} | {e if e is not None else '–'} | {f.replace('|', '/')} |"
           for a, b, c, d, e, f in rows]
    if nh:
        (out).mkdir(parents=True, exist_ok=True)
        (out / "report.md").write_text("\n".join(md), encoding="utf-8")
        print("Đã ghi", out / "report.md")
        return
    md += ["\n**Nhận xét:** M1 cho kế hoạch ngắn bất thường và bị bộ kiểm chứng bắt; M4 làm planner báo vô nghiệm; "
           "M2 và M3 không lộ triệu chứng trên các bài thử (M3: trong toàn bộ dữ liệu IPC 2023, mọi cặp can_traverse đều "
           "kèm visible nên điều kiện là thừa) — kiểm thử trên vài bài không chứng minh được domain đúng.",
           "\n**Cách phát hiện:** (1) kiểm chứng kế hoạch bằng bộ kiểm chứng/VAL trên mô hình đã được xác nhận; "
           "(2) bài IPC luôn có nghiệm nên `unsolvable` là dấu hiệu lỗi mô hình; "
           "(3) độ dài kế hoạch khác hẳn baseline (Fast Downward trên domain chuẩn) là dấu hiệu cần rà lại domain."]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    print("Đã ghi", out / "report.md")


if __name__ == "__main__":
    main()
