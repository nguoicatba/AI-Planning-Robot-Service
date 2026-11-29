# Bộ thứ hai: Barman (robot pha chế) — IPC 2011

Nguồn: IPC 2011, bản tối ưu `barman-opt11-strips`, lấy nguyên văn từ
https://github.com/aibasel/downward-benchmarks/tree/master/barman-opt11-strips (không chỉnh sửa).
Domain: 12 hành động (grasp, leave, fill-shot, refill-shot, empty-shot, clean-shot, pour-shot-to-clean-shaker,
pour-shot-to-used-shaker, empty-shaker, clean-shaker, shake, pour-shaker-to-shot).

Domain có `:action-costs`; planner của nhóm **bỏ qua chi phí, coi mỗi hành động chi phí 1** (so sánh theo độ dài kế hoạch).

Chọn 2 bài mỗi nhóm kích thước:

| Bài | Nguồn | Ly (shot) | Cocktail | Nguyên liệu | Goal | Fact | Action ground |
|---|---|---|---|---|---|---|---|
| b01 | pfile01-001 | 4 | 3 | 3 | 3 | 74 | 438 |
| b02 | pfile01-002 | 4 | 3 | 3 | 3 | 74 | 438 |
| b03 | pfile02-005 | 5 | 4 | 3 | 4 | 94 | 578 |
| b04 | pfile02-006 | 5 | 4 | 3 | 4 | 94 | 578 |
| b05 | pfile03-009 | 6 | 5 | 3 | 5 | 116 | 730 |
| b06 | pfile03-010 | 6 | 5 | 3 | 5 | 116 | 730 |
| b07 | pfile04-013 | 8 | 6 | 3 | 7 | 157 | 1 012 |
| b08 | pfile04-014 | 8 | 6 | 3 | 7 | 157 | 1 012 |
| b09 | pfile05-017 | 9 | 7 | 3 | 8 | 184 | 1 194 |
| b10 | pfile05-018 | 9 | 7 | 3 | 8 | 184 | 1 194 |

Chạy: `python eval\runner.py --bench barman --timeout 300` rồi
`python eval\report.py --csv results\results_barman.csv --out results\report_barman` (nếu dùng `--out results\results_barman.csv`).
Heuristic riêng miền chỉ có cho Rovers → với Barman runner tự bỏ các cấu hình `*_domain`.
