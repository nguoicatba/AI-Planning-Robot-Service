# Đề 6 — Kế hoạch báo cáo và demo

Đề tài: Lập kế hoạch hành động tự động bằng PDDL cho robot tự hành (Rovers, IPC 2023).
Thời lượng gợi ý: khoảng 15 phút trình bày + 4 phút demo + hỏi đáp.

## 1. Bố cục bài nói

| Phần | Thời gian | Nội dung chính | Câu mở đầu gợi ý |
|---|---|---|---|
| 1. Đặt vấn đề | 1' | Đội robot tự hành phải lấy mẫu, chụp ảnh, gửi dữ liệu; bản đồ riêng từng robot, kho chứa có hạn, camera mất hiệu chỉnh sau mỗi lần chụp. Cần máy **tự lập kế hoạch** | "Làm sao để robot tự nghĩ ra chuỗi hành động, mà không ai lập trình sẵn từng bước?" |
| 2. Mục tiêu và yêu cầu | 1' | Bảng đối chiếu yêu cầu đề: 9 action, 10 + 5 bài IPC 2023, tự cài A*, so với Fast Downward | "Đề yêu cầu 7 việc, nhóm đã làm như sau…" |
| 3. Cơ sở lý thuyết | 2' | Tìm đường trong không gian trạng thái; STRIPS; độ khó PSPACE | "Lập kế hoạch thực chất là tìm đường trong một đồ thị khổng lồ không cho sẵn." |
| 4. Dữ liệu và mô hình PDDL | 2' | Vì sao chọn Rovers IPC 2023 (chuẩn, đang dùng trong paper 2025–2026); đọc action `take_image`; bảng 9 action; tài nguyên "token" (store, hiệu chỉnh); domain tự thiết kế ở phụ lục | "Tri thức miền nằm hết trong file này; planner không biết gì về robot." |
| 5. Động cơ suy diễn | 3' | Pipeline: PDDL → grounding → tìm kiếm + heuristic → kiểm tra. BFS / A* / WA* / GBFS; delete relaxation; **heuristic riêng miền C+S+I+K+D+N** và vì sao admissible | "Mẹo cốt lõi: đếm số việc bắt buộc phải làm, mỗi loại việc đếm riêng." |
| 6. Thực nghiệm | 2' | 15 bài; 9 cấu hình tự cài + 2 Fast Downward; coverage, số nút, độ dài; biểu đồ | "Kết quả chính: A* + heuristic riêng miền giải tối ưu e03 với 248 nút, BFS cần 643 nghìn." |
| 7. Phân tích lỗi | 2' | 3 nhóm: không gian trạng thái (BFS chạm 5 triệu trạng thái từ e12); thiếu heuristic (h_max = 4 so với tối ưu 23); mô hình/parser (bản IPC 2011 có action-costs không đọc được) | "Mỗi lỗi trình bày theo: hiện tượng, nguyên nhân, bằng chứng, cách sửa." |
| 8. So sánh phương pháp | 1' | PDDL vs viết code Python riêng | "Cùng planner chạy được cả Rovers lẫn domain bệnh viện mà không sửa thuật toán." |
| 9. Kết luận | 1' | Đạt gì, hạn chế (Python chậm, heuristic chưa tính tương tác goal), hướng phát triển (LM-cut, Floortile) | "Hạn chế lớn nhất là…" |

Demo đặt sau phần 5 hoặc sau phần 6.

## 2. Các điểm phải nói được bằng lời

- **Vì sao h_max yếu ở Rovers:** bỏ delete nên camera hiệu chỉnh 1 lần chụp được mọi ảnh, rover "đứng ở mọi nơi đã đi qua" ⇒ h_max(s0) = 4 trong khi tối ưu e03 = 23.
- **A* + h_max chậm hơn cả BFS ở e03** (21,7 s so với 12,9 s): giảm số nút chưa tới 2 lần nhưng mỗi nút đắt hơn hàng chục lần.
- **Heuristic riêng miền:** e15 có h(s0) = 41 = đúng độ dài tối ưu ⇒ A* chỉ mở 41 nút; e03: 248 nút so với 643 454 của BFS. Đây là câu trả lời cho mục tiêu "sinh chuỗi hành động tối ưu".
- **WA\* + h_FF giải 10/10 bộ chính** với kế hoạch gần tối ưu (e18: 30 bước, tối ưu 27); GBFS nhanh nhưng dài hơn (32–33 bước).
- **Bài medium:** chỉ GBFS + heuristic riêng miền giải được 4/5 (m05: 283 bước, 4,9 s); không planner tối ưu nào giải được.

> Số liệu trên từ lần chạy sơ bộ timeout 60 s. Khi báo cáo, thay bằng số của lần chạy chính thức (`run_all.bat`, 300 s × 3 lần, có Fast Downward).

## 3. Kịch bản demo (4 phút)

**Cách 1 — giao diện (khuyên dùng):** double-click `demo.bat` → trình duyệt mở http://localhost:8501.
1. Tab ①, bài `e09`, "A* + heuristic riêng miền" → Chạy. Kéo thanh **Bước** 0 → 6: rover hiệu chỉnh 2 camera, chụp 2 ảnh, gửi về lander; bảng mục tiêu chuyển ⬜ → ✅.
2. Bài `e18` (3 rover, 27 bước tối ưu): kéo thanh bước để thấy mũi tên `navigate` và kho đầy/trống.
3. Tab ②, bài `e03`, chọn BFS / A* + h_max / A* + riêng miền / GBFS + h_FF → Chạy so sánh: 3 cấu hình tối ưu cùng 23 bước nhưng số nút 643 nghìn / 364 nghìn / **248**; GBFS 25 bước.
4. Bài `m05` + "GBFS + heuristic riêng miền": 87 mục tiêu, ~5 s, 283 bước.
5. Tab ③: biểu đồ coverage để chốt.

**Cách 2 — dòng lệnh** (dự phòng). Chuẩn bị: terminal đã kích hoạt `.venv`, chữ cỡ 18+, lệnh soạn sẵn.

1. Mở `domain\domain.pddl`, chỉ vào `take_image`: "chụp xong là mất hiệu chỉnh — đây là luật".
2. Bài nhỏ, BFS ra kế hoạch tối ưu và hợp lệ:
   ```bat
   python -m planner.plan domain\domain.pddl problems\e09.pddl --search bfs
   ```
   Đọc 6 bước (hiệu chỉnh 2 camera → chụp 2 ảnh → gửi 2 ảnh), chỉ vào `valid: true`.
3. So các thuật toán trên e03:
   ```bat
   python -m planner.plan domain\domain.pddl problems\e03.pddl --search astar --h hmax
   python -m planner.plan domain\domain.pddl problems\e03.pddl --search astar --h domain
   python -m planner.plan domain\domain.pddl problems\e03.pddl --search gbfs --h hff
   ```
   Cùng 23 bước tối ưu: h_max mở ~364 nghìn nút (~20 s), heuristic riêng miền chỉ 248 nút. GBFS nhanh nhưng 25 bước.
4. Heuristic "hoàn hảo":
   ```bat
   python -m planner.plan domain\domain.pddl problems\e15.pddl --search astar --h domain
   ```
   Chỉ vào `h_init: 41` và `plan_length: 41`, `expanded: 41`.
5. Bài lớn: `problems\m05.pddl --search gbfs --h domain` (~5 s, 283 bước), rồi mở `results\report\coverage.png` để chốt.

**Dự phòng:** quay sẵn video màn hình đoạn demo. Không demo BFS trên e12 trở lên (chạy rất lâu).

## 4. Phân vai nhóm (4 người)

| Người | Phần trình bày | Trả lời câu hỏi về |
|---|---|---|
| 1 | Phần 1–3 | lý thuyết: STRIPS, độ khó |
| 2 | Phần 4 | dữ liệu IPC 2023, PDDL, domain phụ lục |
| 3 | Phần 5 + demo | thuật toán, heuristic |
| 4 | Phần 6–9 | thực nghiệm, phân tích lỗi |

Ai cũng phải trả lời được 3 câu: A* tối ưu khi nào, vì sao h_add không admissible, vì sao dùng PDDL.

## 5. Bốn câu hỏi khó nên tập kỹ

1. **"Chứng minh A* với h admissible cho lời giải tối ưu."** Luôn còn một nút trên đường tối ưu có f ≤ C*, nên A* phải lấy nút đó trước khi lấy một đích tệ hơn.
2. **"Heuristic riêng miền có admissible không?"** Có. h = C + S + I + K + D + N: mỗi số hạng đếm số action tối thiểu của một loại (communicate, sample, take_image, calibrate, drop, navigate); các loại rời nhau nên tổng vẫn là cận dưới. Riêng N lấy max chứ không cộng vì một chuyến đi phục vụ được nhiều goal. Có test chứng minh trùng độ dài BFS.
3. **"Domain lấy sẵn thì phần biểu diễn tri thức của nhóm ở đâu?"** Phân tích domain (tĩnh/động, tài nguyên token, dữ liệu gắn rover) quyết định cách viết heuristic; ngoài ra nhóm tự thiết kế domain hospital-robot 10 action ở phụ lục, cùng planner chạy được. Dùng benchmark IPC để kết quả so sánh được với Fast Downward và các paper.
4. **"Python chậm hơn Fast Downward thì so có công bằng không?"** So số nút mở rộng và độ dài kế hoạch (không phụ thuộc ngôn ngữ), không chỉ so thời gian.

## 6. Checklist trước buổi bảo vệ

- [ ] Cài Docker Desktop, bỏ `REM` ở dòng `set FD_MODE=docker` trong `run_all.bat`
- [ ] Chạy `run_all.bat` (300 s × 3 lần), cập nhật số liệu chính thức vào slide
- [ ] Rà lại bảng "Bài thất bại" trong `results\report\report.md`
- [ ] Chạy thử toàn bộ lệnh demo trên máy trình chiếu; quay video dự phòng
- [ ] Mỗi thành viên tập phần của mình + 3 câu bắt buộc
