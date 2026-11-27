# Thí nghiệm mô hình hoá PDDL sai

Planner chạy BFS trên domain SAI; kế hoạch được kiểm chứng bằng domain GỐC.

| Lỗi | Bài | Độ dài đúng (domain gốc) | Trạng thái (domain sai) | Độ dài (domain sai) | Kết luận |
|---|---|---|---|---|---|
| N1 quên hiệu ứng xoá (lay-mon không chiếm ngăn) | p02 | 18 | solved | 18 | hợp lệ ở thế giới thật |
| N1 quên hiệu ứng xoá (lay-mon không chiếm ngăn) | p03 | 20 | solved | 19 | SAI ở thế giới thật — Bước 12 (lay-mon robot1 mon-khach1-2 ngan1-1 bep): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N1 quên hiệu ứng xoá (lay-mon không chiếm ngăn) | p04 | 28 | solved | 27 | SAI ở thế giới thật — Bước 24 (don-bat robot1 ban1 ngan1-1 kv2): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N1 quên hiệu ứng xoá (lay-mon không chiếm ngăn) | p05 | 37 | solved | 32 | SAI ở thế giới thật — Bước 22 (lay-mon robot1 mon-khach1-2 ngan1-1 bep): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p02 | 18 | solved | 18 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p03 | 20 | solved | 20 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p04 | 28 | solved | 28 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p05 | 37 | solved | 37 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p02 | 18 | solved | 18 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p03 | 20 | solved | 20 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p04 | 28 | solved | 28 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p05 | 37 | solved | 37 | hợp lệ ở thế giới thật |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p02 | 18 | solved | 18 | hợp lệ ở thế giới thật |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p03 | 20 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p04 | 28 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p05 | 37 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |