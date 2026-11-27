# Domain tự thiết kế: robot dịch vụ nhà hàng (`robot-nha-hang`)

Đây là phần **biểu diễn tri thức** do nhóm tự làm cho Đề 6. Rovers (IPC 2023) và Barman (IPC 2011) giữ vai trò benchmark chuẩn để kiểm chứng bộ giải.

## 1. Bài toán bằng lời

Nhà hàng có cửa ra vào, các khu bàn, bếp, quầy bar, khu rửa bát và trạm sạc. Robot phục vụ làm trọn một lượt khách:
- **Đón** khách ở cửa, **dẫn** khách tới một bàn **trống và sạch**.
- **Nhận order** tại bàn.
- **Lấy món** ở bếp (đồ ăn) hoặc quầy bar (đồ uống) lên **khay có số ngăn giới hạn**, rồi **phục vụ** đúng bàn.
- Với bàn còn bát bẩn của khách trước: **dọn bát** lên khay, **trả bát** ở khu rửa, **lau bàn**.
- Mỗi bước đi tốn 1 mức **pin**; hết pin thì phải về trạm **sạc**.

**Mục tiêu:** mọi món đã phục vụ, mọi bàn sạch, mọi ngăn khay trống.

**Vì sao đây là bài toán planning thật:** khay giới hạn ngăn, và một ngăn chứa *hoặc* món sạch *hoặc* bát bẩn. Planner phải tự quyết bưng mấy món một lượt, tiện đường thì dọn bát luôn, lau bàn nào trước để còn bàn xếp khách, và lúc nào về sạc. Đây đúng là thách thức "ít lượt đi giữa bếp và bar" mà Mohseni-Kabir et al. (2021, *Waiting Tables as a Robot Planning Problem*) nêu.

**Mức trừu tượng:** giả định robot đã tự định vị và điều hướng được, nên hành động `di` chỉ là "sang khu kề bên". Phần này cố ý **không mô hình hoá** vì PDDL cổ điển giả định hành động tất định:
- giao tiếp, cảm xúc của khách;
- khách đổi ý;
- tránh người đi lại;
- thời gian ăn.

## 2. Kiểu và sự kiện

`types`: robot, cho (vị trí), ban, khach, mon, ngan (ngăn khay), muc-pin

| Nhóm | Predicate | Ý nghĩa |
|---|---|---|
| Tĩnh | `noi`, `la-cua`, `la-khu-rua`, `la-tram-sac` | Bản đồ |
| Tĩnh | `ban-tai ?b ?c`, `lay-tai ?m ?c`, `mon-cua ?m ?k`, `ngan-cua ?n ?r` | Bàn ở khu nào, món lấy ở bếp hay bar, món của khách nào, ngăn của robot nào |
| Tĩnh | `giam ?l1 ?l2`, `pin-day ?l` | Thang mức pin |
| Thay đổi | `o`, `pin`, `ranh-tay`, `dang-dan` | Trạng thái robot |
| Thay đổi | `khach-cho`, `khach-ngoi` | Trạng thái khách |
| Thay đổi | `ban-trong`, `ban-sach`, `co-bat-ban`, `da-don` | Trạng thái bàn |
| Thay đổi | `chua-goi`, `da-goi`, `mon-tren`, `da-phuc-vu` | Trạng thái món |
| Thay đổi | `ngan-trong`, `bat-ban-tren` | Trạng thái khay |

## 3. Mười hành động

| # | Hành động | Cần gì (precondition) | Thành đúng | Hết đúng |
|---|---|---|---|---|
| 1 | `di` | ở chỗ A, A nối B, pin mức l, l giảm được | ở B, pin l−1 | ở A, pin l |
| 2 | `don-khach` | ở cửa, khách đang chờ, rảnh tay | đang dẫn khách | khách chờ, rảnh tay |
| 3 | `xep-ban` | ở khu của bàn, đang dẫn khách, bàn trống **và** sạch | khách ngồi bàn, rảnh tay | đang dẫn, bàn trống |
| 4 | `nhan-order` | ở khu của bàn, khách ngồi bàn, món của khách, món chưa gọi | món đã gọi | món chưa gọi |
| 5 | `lay-mon` | ở nơi lấy món (bếp/bar), món đã gọi, ngăn trống | món trên ngăn | ngăn trống, đã gọi |
| 6 | `phuc-vu` | ở khu của bàn, khách ngồi bàn, món của khách nằm trên ngăn | món đã phục vụ, ngăn trống | món trên ngăn |
| 7 | `don-bat` | ở khu của bàn, bàn có bát bẩn, ngăn trống | bát bẩn trên ngăn, bàn đã dọn | bàn có bát bẩn, ngăn trống |
| 8 | `tra-bat` | ở khu rửa, ngăn chứa bát bẩn | ngăn trống | bát bẩn trên ngăn |
| 9 | `lau-ban` | ở khu của bàn, bàn đã dọn | bàn sạch | bàn đã dọn |
| 10 | `sac-pin` | ở trạm sạc, pin mức l | pin đầy | pin l |

Chuỗi phụ thuộc giữa các hành động:
- `don-bat → tra-bat` và `don-bat → lau-ban → xep-ban`: bàn bẩn phải dọn, lau xong mới xếp được khách.
- `don-khach → xep-ban → nhan-order → lay-mon → phuc-vu`.
- `di` ↔ `sac-pin`.

**Lỗi mô hình đã tự phát hiện khi thiết kế:** ban đầu `nhan-order` chỉ thêm `da-goi`, không có `chua-goi`. Vì `lay-mon` xoá `da-goi`, robot có thể *order lại cùng một món* và lấy ra lần thứ hai. Đã sửa bằng predicate `chua-goi`, bị xoá khi order. Đây là ví dụ thật cho mục "phân tích lỗi do mô hình PDDL sai".

## 4. Bộ 10 bài toán (sinh bằng `gen_problem.py`, seed = số thứ tự bài)

```
python nhahang/gen_problem.py --ladder nhahang/problems
```
Bản đồ: `cua – kv1 – … – kvN – bep – khu-rua`, thêm `quay-bar` nối `kv1` và `tram-sac` nối `bep`. Robot xuất phát ở bếp với pin đầy.

| Bài | Khu | Bàn | Khách | Món | Ngăn khay | Bàn bẩn | Pin | Robot | Goal | Fact | Action ground |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p01 | 1 | 1 | 1 | 1 | 1 | 0 | 20 | 1 | 3 | 38 | 226 |
| p02 | 2 | 2 | 1 | 2 | 1 | 0 | 20 | 1 | 5 | 46 | 274 |
| p03 | 2 | 2 | 1 | 2 | 2 | 1 | 20 | 1 | 6 | 53 | 285 |
| p04 | 3 | 3 | 2 | 2 | 2 | 1 | 20 | 1 | 7 | 62 | 336 |
| p05 | 3 | 3 | 2 | 4 | 2 | 1 | 20 | 1 | 9 | 72 | 358 |
| p06 | 4 | 4 | 2 | 4 | 2 | 2 | **12** | 1 | 10 | 71 | 279 |
| p07 | 4 | 4 | 3 | 6 | 3 | 2 | 20 | 1 | 13 | 103 | 481 |
| p08 | 5 | 5 | 3 | 6 | 3 | 3 | **14** | 1 | 14 | 105 | 438 |
| p09 | 5 | 6 | 4 | 8 | 2×2 | 3 | 20 | **2** | 18 | 182 | 1160 |
| p10 | 6 | 6 | 4 | 12 | 2×3 | 3 | **16** | **2** | 24 | 232 | 1408 |

Độ khó tăng theo 4 trục: số món/khách, số bàn bẩn, **pin ít** (bắt buộc ghé sạc: p06, p08, p10) và **2 robot** (p09, p10).

## 5. Heuristic riêng miền (`RestaurantHeuristic`, admissible)

`h = PV + LM + NO + DK + XB + DB + TB + LB + N`. Mỗi số hạng đếm cận dưới số action **của một loại**:

| Số hạng | Hành động | Đếm gì |
|---|---|---|
| PV | phuc-vu | món chưa phục vụ |
| LM | lay-mon | món chưa phục vụ và chưa lên khay |
| NO | nhan-order | món chưa gọi |
| DK | don-khach | khách còn chờ |
| XB | xep-ban | khách chưa ngồi |
| DB | don-bat | bàn còn bát bẩn |
| TB | tra-bat | chồng bát bẩn trên bàn hoặc trên khay |
| LB | lau-ban | bàn chưa sạch |
| N | di | số bước đi tối thiểu (BFS trên đồ thị `noi`) |

Cách tính N:
- **1 robot:** lấy max trên các "chuỗi điểm phải ghé" của từng việc. Ví dụ món chưa gọi: robot → bàn → bếp → bàn.
- **Nhiều robot:** lấy max khoảng cách tới điểm phải ghé, tính từ robot gần nhất.

Các loại action rời nhau nên tổng không vượt quá số action còn lại, tức là heuristic admissible. Heuristic bỏ qua pin, nên đánh giá thấp khi pin ít. Đó là điểm để phân tích lỗi.

Kiểm chứng: `tests/test_nhahang.py` so A* + heuristic này với BFS (tối ưu) trên p01–p04. Bảng dưới cho thấy khớp cả p01–p06.

## 6. Kết quả sơ bộ (timeout 60 s, 1 lần chạy, máy sandbox)

| Bài | Tối ưu | BFS (nút mở) | A*+h_max | **A*+h_domain** | GBFS+h_FF | GBFS+h_domain | FD LM-cut | FD LAMA |
|---|---|---|---|---|---|---|---|---|
| p01 | 10 | 10 (97) | 10 (16) | **10 (10)** | 10 | 10 | 10 | 10 |
| p02 | 18 | 18 (1.216) | 18 (396) | **18 (58)** | 18 | 18 | 18 | 18 |
| p03 | 20 | 20 (6.945) | 20 (2.300) | **20 (114)** | 22 | 20 | 20 | 24 |
| p04 | 28 | 28 (49.197) | 28 (16.125) | **28 (1.549)** | 39 | 32 | 28 | 33 |
| p05 | 37 | 37 (639.443) | 37 (393.123) | **37 (13.977)** | 45 | 39 | 37 (5,4 s) | 39 |
| p06 | 52 | 52 (1.677.507) | timeout | **52 (170.687)** | 57 | 60 | 52 (19,6 s) | 63 |
| p07 | ? | quá giới hạn nút | timeout | timeout | 70 | 86 | timeout | 57 |
| p08 | ? | timeout | timeout | timeout | 104 | 110 | timeout | 127 |
| p09 | ? | timeout | timeout | timeout | **129** | timeout | timeout | **timeout** |
| p10 | ? | timeout | timeout | timeout | timeout | timeout | timeout | 137 |

Mọi plan tìm được đều qua validator.

Nhận xét chính:
- Heuristic riêng miền giảm số nút mở khoảng **10–60 lần** so với BFS và tới 28 lần so với h_max, mà vẫn tối ưu (p06: 170 nghìn so với 1,68 triệu nút).
- Bài tối ưu: A*+h_domain và FD LM-cut cùng giải tới p06 và cho cùng độ dài plan.
- Bài lớn: không cấu hình nào giải hết 10 bài.
  - p09 (2 robot, khay 2 ngăn) làm LAMA timeout, nhưng GBFS+h_FF tự cài lại giải được.
  - p10 thì chỉ LAMA giải được.
- Nguyên nhân thất bại ứng với 3 loại lỗi đề yêu cầu phân tích:
  - **Không gian trạng thái quá lớn:** 2 robot, nhiều mức pin.
  - **Heuristic thiếu thông tin:** h_domain bỏ qua pin nên dẫn sai hướng ở p08 và p10.
  - **Mô hình sai:** lỗi `chua-goi` ở mục 3.

Kết quả chạy `eval.runner` (timeout 30 s), lấy từ `results/report_nhahang/report.md`. Đây là tỷ lệ giải trên 10 bài:

| Planner | fd_lama | gbfs_hff | gbfs_domain | wastar_hff | astar_domain | bfs | fd_lmcut | astar_hmax |
|---|---|---|---|---|---|---|---|---|
| Giải được | 9/10 | 9/10 | 8/10 | 7/10 | 6/10 | 6/10 | 6/10 | 4/10 |

Chạy đánh giá đầy đủ:
```
python -m eval.runner --bench nhahang --timeout 300 --out results\results_nhahang.csv
python -m eval.report --csv results\results_nhahang.csv --out results\report_nhahang
```
