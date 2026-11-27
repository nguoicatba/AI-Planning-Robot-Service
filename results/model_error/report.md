# Thí nghiệm mô hình hoá PDDL sai

Planner chạy BFS trên domain SAI; kế hoạch được kiểm chứng bằng domain GỐC.

| Lỗi | Bài | Độ dài đúng (domain gốc) | Trạng thái (domain sai) | Độ dài (domain sai) | Kết luận |
|---|---|---|---|---|---|
| M1 quên hiệu ứng xoá (take_image không làm mất hiệu chỉnh) | e03 | 23 | solved | 22 | SAI ở thế giới thật — Bước 4 (take_image rover1 waypoint1 objective1 camera1 low_res): thiếu precondition [('calibrated', 'camera1', 'rover1')] |
| M1 quên hiệu ứng xoá (take_image không làm mất hiệu chỉnh) | e06 | 20 | solved | 19 | SAI ở thế giới thật — Bước 8 (take_image rover1 waypoint4 objective1 camera1 high_res): thiếu precondition [('calibrated', 'camera1', 'rover1')] |
| M1 quên hiệu ứng xoá (take_image không làm mất hiệu chỉnh) | e09 | 6 | solved | 6 | hợp lệ ở thế giới thật |
| M1 quên hiệu ứng xoá (take_image không làm mất hiệu chỉnh) | data/rovers_easy_p02 | 16 | solved | 15 | SAI ở thế giới thật — Bước 5 (take_image rover1 waypoint4 objective1 camera1 low_res): thiếu precondition [('calibrated', 'camera1', 'rover1')] |
| M2 thiếu tiền điều kiện (communicate bỏ visible tới lander) | e03 | 23 | solved | 23 | hợp lệ ở thế giới thật |
| M2 thiếu tiền điều kiện (communicate bỏ visible tới lander) | e06 | 20 | solved | 20 | hợp lệ ở thế giới thật |
| M2 thiếu tiền điều kiện (communicate bỏ visible tới lander) | e09 | 6 | solved | 6 | hợp lệ ở thế giới thật |
| M2 thiếu tiền điều kiện (communicate bỏ visible tới lander) | data/rovers_easy_p02 | 16 | solved | 16 | hợp lệ ở thế giới thật |
| M3 thiếu tiền điều kiện (navigate bỏ visible) | e03 | 23 | solved | 23 | hợp lệ ở thế giới thật |
| M3 thiếu tiền điều kiện (navigate bỏ visible) | e06 | 20 | solved | 20 | hợp lệ ở thế giới thật |
| M3 thiếu tiền điều kiện (navigate bỏ visible) | e09 | 6 | solved | 6 | hợp lệ ở thế giới thật |
| M3 thiếu tiền điều kiện (navigate bỏ visible) | data/rovers_easy_p02 | 16 | solved | 16 | hợp lệ ở thế giới thật |
| M4 quên hiệu ứng thêm (take_image không tạo have_image) | e03 | 23 | unsolvable | – | planner báo `unsolvable` (bài IPC luôn có nghiệm) |
| M4 quên hiệu ứng thêm (take_image không tạo have_image) | e06 | 20 | unsolvable | – | planner báo `unsolvable` (bài IPC luôn có nghiệm) |
| M4 quên hiệu ứng thêm (take_image không tạo have_image) | e09 | 6 | unsolvable | – | planner báo `unsolvable` (bài IPC luôn có nghiệm) |
| M4 quên hiệu ứng thêm (take_image không tạo have_image) | data/rovers_easy_p02 | 16 | unsolvable | – | planner báo `unsolvable` (bài IPC luôn có nghiệm) |

**Nhận xét:** M1 cho kế hoạch ngắn bất thường và bị bộ kiểm chứng bắt; M4 làm planner báo vô nghiệm; M2 và M3 không lộ triệu chứng trên các bài thử (M3: trong toàn bộ dữ liệu IPC 2023, mọi cặp can_traverse đều kèm visible nên điều kiện là thừa) — kiểm thử trên vài bài không chứng minh được domain đúng.

**Cách phát hiện:** (1) kiểm chứng kế hoạch bằng bộ kiểm chứng/VAL trên mô hình đã được xác nhận; (2) bài IPC luôn có nghiệm nên `unsolvable` là dấu hiệu lỗi mô hình; (3) độ dài kế hoạch khác hẳn baseline (Fast Downward trên domain chuẩn) là dấu hiệu cần rà lại domain.