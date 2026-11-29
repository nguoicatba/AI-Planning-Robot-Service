# Thí nghiệm mô hình hoá PDDL sai

Planner chạy BFS trên domain SAI; kế hoạch được kiểm chứng bằng domain GỐC.

| Lỗi | Bài | Độ dài đúng (domain gốc) | Trạng thái (domain sai) | Độ dài (domain sai) | Kết luận |
|---|---|---|---|---|---|
| N1 quên hiệu ứng xoá (lay-do-an, lay-do-uong không chiếm ngăn) | p02 | 19 | solved | 17 | SAI ở thế giới thật — Bước 14 (lay-do-an robot1 mon-khach1-2 ngan1-1 o-1-5): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N1 quên hiệu ứng xoá (lay-do-an, lay-do-uong không chiếm ngăn) | p03 | 24 | solved | 23 | SAI ở thế giới thật — Bước 15 (don-bat robot1 ban1 ngan1-1 o-1-2): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N1 quên hiệu ứng xoá (lay-do-an, lay-do-uong không chiếm ngăn) | p04 | 36 | solved | 34 | SAI ở thế giới thật — Bước 24 (lay-do-an robot1 mon-khach2-1 ngan1-2 o-1-7): thiếu precondition [('ngan-trong', 'ngan1-2')] |
| N1 quên hiệu ứng xoá (lay-do-an, lay-do-uong không chiếm ngăn) | p05 | 42 | solved | 37 | SAI ở thế giới thật — Bước 26 (lay-do-an robot1 mon-khach2-1 ngan1-1 o-1-7): thiếu precondition [('ngan-trong', 'ngan1-1')] |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p02 | 19 | solved | 19 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p03 | 24 | solved | 24 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p04 | 36 | solved | 36 | hợp lệ ở thế giới thật |
| N2 thiếu tiền điều kiện (xep-ban bỏ ban-sach) | p05 | 42 | solved | 42 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p02 | 19 | solved | 19 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p03 | 24 | solved | 24 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p04 | 36 | solved | 36 | hợp lệ ở thế giới thật |
| N3 thiếu predicate chua-goi (order lại được) | p05 | 42 | solved | 42 | hợp lệ ở thế giới thật |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p02 | 19 | solved | 19 | hợp lệ ở thế giới thật |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p03 | 24 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p04 | 36 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |
| N4 quên hiệu ứng thêm (lau-ban không tạo ban-sach) | p05 | 42 | unsolvable | – | planner báo `unsolvable` (bài gốc luôn có nghiệm) |