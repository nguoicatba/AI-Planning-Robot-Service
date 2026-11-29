# Domain tự thiết kế: robot dịch vụ nhà hàng (`robot-nha-hang`)

Đây là phần **biểu diễn tri thức** do nhóm tự làm cho Đề 6. Rovers (IPC 2023) giữ vai trò benchmark chuẩn để kiểm chứng bộ giải.

## 1. Bài toán bằng lời

Nhà hàng có cửa ra vào, các khu bàn, bếp, quầy bar, khu rửa bát và trạm sạc. Robot phục vụ làm trọn một lượt khách:
- **Đón** khách ở cửa, **dẫn** khách tới một bàn **trống và sạch**.
- **Nhận order** tại bàn.
- **Lấy món** ở bếp (đồ ăn) hoặc quầy bar (đồ uống) lên **khay có số ngăn giới hạn**, rồi **phục vụ** đúng bàn.
- Với bàn còn bát bẩn của khách trước: **dọn bát** lên khay, **trả bát** ở khu rửa, **lau bàn**.
- Mỗi bước đi tốn 1 mức **pin**; hết pin thì phải về trạm **sạc**.

**Mục tiêu:** mọi món đã phục vụ, mọi bàn sạch, mọi ngăn khay trống.

**Vì sao đây là bài toán planning thật:** khay giới hạn ngăn, và một ngăn chứa *hoặc* món sạch *hoặc* bát bẩn. Planner phải tự quyết bưng mấy món một lượt, tiện đường thì dọn bát luôn, lau bàn nào trước để còn bàn xếp khách, và lúc nào về sạc. Đây đúng là thách thức "ít lượt đi giữa bếp và bar" mà Mohseni-Kabir et al. (2021, *Waiting Tables as a Robot Planning Problem*) nêu.

**Bản đồ là lưới ô vuông, mỗi ô chứa đúng một vật** — cách biểu diễn chuẩn của các miền lưới trong IPC (Sokoban, VisitAll, Floortile) và của môi trường nhà bếp Overcooked-AI:

```
##B######      #  tường          .  sàn (robot đi được)   D  cửa
D.......K      T  bàn ăn         K  bếp                   B  quầy bar
#.T.T.T.#      S  khu rửa bát    C  trạm sạc
#.......S
######C##      (bài p04)
```

Robot đứng trên ô sàn, mỗi lần `di` sang một ô kề theo 4 hướng, và **tương tác với vật ở ô kề bên** (giống Overcooked): phục vụ bàn từ bất kỳ ô sàn nào sát bàn, lấy món ở ô sát bếp hoặc sát quầy bar, trả bát ở ô sát khu rửa, sạc ở ô sát trạm sạc, đón khách ở ô sát cửa.

**Mức trừu tượng:** giả định robot đã tự định vị được, nên `di` chỉ là "sang ô kề bên". Phần này cố ý **không mô hình hoá** vì PDDL cổ điển giả định hành động tất định:
- giao tiếp, cảm xúc của khách;
- khách đổi ý;
- tránh người đi lại;
- thời gian ăn.

## 2. Kiểu và sự kiện

`types`: robot, cho (một ô sàn của lưới, tên `o-<hàng>-<cột>`), ban, khach, mon, ngan (ngăn khay), muc-pin

| Nhóm | Predicate | Ý nghĩa |
|---|---|---|
| Tĩnh | `noi`, `la-cua`, `la-bep`, `la-quay-bar`, `la-khu-rua`, `la-tram-sac` | Bản đồ: ô sàn kề nhau; ô sát cửa / bếp / quầy bar / khu rửa / trạm sạc |
| Tĩnh | `ban-tai ?b ?c`, `mon-cua ?m ?k`, `ngan-cua ?n ?r` | Ô sàn nào sát bàn (phục vụ được từ đó), món của khách nào, ngăn của robot nào |
| Tĩnh | `do-an ?m`, `do-uong ?m` | Loại món: đồ ăn lấy ở bếp, đồ uống lấy ở quầy bar |
| Tĩnh | `giam ?l1 ?l2`, `pin-day ?l` | Thang mức pin |
| Thay đổi | `o`, `pin`, `ranh-tay`, `dang-dan` | Trạng thái robot |
| Thay đổi | `trong` | Ô sàn không có robot (mỗi ô tối đa 1 robot) |
| Thay đổi | `khach-cho`, `khach-ngoi` | Trạng thái khách |
| Thay đổi | `ban-trong`, `ban-sach`, `co-bat-ban`, `da-don` | Trạng thái bàn |
| Thay đổi | `chua-goi`, `da-goi`, `mon-tren`, `da-phuc-vu` | Trạng thái món |
| Thay đổi | `ngan-trong`, `bat-ban-tren` | Trạng thái khay |

## 3. Mười một hành động

| # | Hành động | Cần gì (precondition) | Thành đúng | Hết đúng |
|---|---|---|---|---|
| 1 | `di` | ở ô A, A kề ô B, **B trống**, pin mức l, l giảm được | ở B, pin l−1, A trống | ở A, pin l, B trống |
| 2 | `don-khach` | ở ô sát cửa, khách đang chờ, rảnh tay | đang dẫn khách | khách chờ, rảnh tay |
| 3 | `xep-ban` | ở ô sát bàn, đang dẫn khách, bàn trống **và** sạch | khách ngồi bàn, rảnh tay | đang dẫn, bàn trống |
| 4 | `nhan-order` | ở ô sát bàn, khách ngồi bàn, món của khách, món chưa gọi | món đã gọi | món chưa gọi |
| 5 | `lay-do-an` | ở ô sát bếp, món là đồ ăn, đã gọi, ngăn trống | món trên ngăn | ngăn trống, đã gọi |
| 6 | `lay-do-uong` | ở ô sát quầy bar, món là đồ uống, đã gọi, ngăn trống | món trên ngăn | ngăn trống, đã gọi |
| 7 | `phuc-vu` | ở ô sát bàn, khách ngồi bàn, món của khách nằm trên ngăn | món đã phục vụ, ngăn trống | món trên ngăn |
| 8 | `don-bat` | ở ô sát bàn, bàn có bát bẩn, ngăn trống | bát bẩn trên ngăn, bàn đã dọn | bàn có bát bẩn, ngăn trống |
| 9 | `tra-bat` | ở ô sát khu rửa, ngăn chứa bát bẩn | ngăn trống | bát bẩn trên ngăn |
| 10 | `lau-ban` | ở ô sát bàn, bàn đã dọn | bàn sạch | bàn đã dọn |
| 11 | `sac-pin` | ở ô sát trạm sạc, pin mức l | pin đầy | pin l |

**Hai ràng buộc chung:** (1) trừ `di` và `xep-ban`, mọi hành động đều cần `ranh-tay`, nên khi đang dẫn khách robot chỉ được đi và xếp bàn; (2) `di` chỉ vào ô `trong`, nên hai robot không đứng chung ô hay đi xuyên qua nhau. Cả hai được thêm sau khi xem kế hoạch trên demo: trước đó ở p06 robot vừa dẫn khách vừa đi sạc pin, trả bát.

Chuỗi phụ thuộc giữa các hành động:
- `don-bat → tra-bat` và `don-bat → lau-ban → xep-ban`: bàn bẩn phải dọn, lau xong mới xếp được khách.
- `don-khach → xep-ban → nhan-order → lay-do-an | lay-do-uong → phuc-vu`.
- `di` ↔ `sac-pin`.

**Lỗi mô hình đã tự phát hiện khi thiết kế:** ban đầu `nhan-order` chỉ thêm `da-goi`, không có `chua-goi`. Vì `lay-do-an`/`lay-do-uong` xoá `da-goi`, robot có thể *order lại cùng một món* và lấy ra lần thứ hai. Đã sửa bằng predicate `chua-goi`, bị xoá khi order. Đây là ví dụ thật cho mục "phân tích lỗi do mô hình PDDL sai".

## 4. Bộ 10 bài toán (sinh bằng `gen_problem.py`, seed = số thứ tự bài)

```
python nhahang/gen_problem.py --ladder nhahang/problems
```
Bộ sinh dựng bản đồ ký tự theo số bàn (1 hàng bàn nếu ≤ 3 bàn, 2 hàng nếu nhiều hơn, luôn có lối đi giữa các bàn), rồi chuyển sang PDDL:
- mỗi ô `.` → một đối tượng `cho` tên `o-<hàng>-<cột>`; `noi` nối hai ô sàn kề nhau theo 4 hướng (như `connected` của VisitAll);
- `ban-tai`, `la-bep`, `la-quay-bar`, `la-cua`, `la-khu-rua`, `la-tram-sac` → các ô sàn kề bàn / bếp / quầy bar / cửa / khu rửa / trạm sạc;
- mỗi món là `do-an` (≈ 70%) hoặc `do-uong` (≈ 30%, tham số `--do-uong`).

Bản đồ được ghi ở đầu mỗi file problem (dòng `;; |`) để demo vẽ đúng từng ô. Robot xuất phát ở ô sát bếp, pin đầy. Domain **không đổi** khi đổi bản đồ.

| Bài | Lưới | Ô sàn | Bàn | Khách | Món | Ngăn khay | Bàn bẩn | Pin | Robot | Goal | Fact | Action ground |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p01 | 5×5 | 8 | 1 | 1 | 1 | 1 | 0 | 30 | 1 | 3 | 50 | 525 |
| p02 | 5×7 | 13 | 2 | 1 | 2 | 1 | 0 | 30 | 1 | 5 | 62 | 914 |
| p03 | 5×7 | 13 | 2 | 1 | 2 | 2 | 1 | 30 | 1 | 6 | 69 | 946 |
| p04 | 5×9 | 18 | 3 | 2 | 2 | 2 | 1 | 30 | 1 | 7 | 82 | 1347 |
| p05 | 5×9 | 18 | 3 | 2 | 4 | 2 | 1 | 30 | 1 | 9 | 92 | 1423 |
| p06 | 7×7 | 21 | 4 | 2 | 4 | 2 | 2 | **16** | 1 | 10 | 87 | 1045 |
| p07 | 7×7 | 21 | 4 | 3 | 6 | 3 | 2 | 40 | 1 | 13 | 135 | 2449 |
| p08 | 7×9 | 30 | 5 | 3 | 6 | 3 | 3 | **20** | 1 | 14 | 131 | 2153 |
| p09 | 7×9 | 29 | 6 | 4 | 8 | 2×2 | 3 | 40 | **2** | 18 | 260 | 6982 |
| p10 | 7×9 | 29 | 6 | 4 | 12 | 2×3 | 3 | **24** | **2** | 24 | 284 | 5992 |

Độ khó tăng theo 5 trục: kích thước lưới, số món/khách, số bàn bẩn, **pin ít** (bắt buộc ghé sạc: p06, p08, p10) và **2 robot** (p09, p10).

## 5. Heuristic riêng miền (`RestaurantHeuristic`, admissible)

`h = PV + LM + NO + DK + XB + DB + TB + LB + N`. Mỗi số hạng đếm cận dưới số action **của một loại**:

| Số hạng | Hành động | Đếm gì |
|---|---|---|
| PV | phuc-vu | món chưa phục vụ |
| LM | lay-do-an, lay-do-uong | món chưa phục vụ và chưa lên khay |
| NO | nhan-order | món chưa gọi |
| DK | don-khach | khách còn chờ |
| XB | xep-ban | khách chưa ngồi |
| DB | don-bat | bàn còn bát bẩn |
| TB | tra-bat | chồng bát bẩn trên bàn hoặc trên khay |
| LB | lau-ban | bàn chưa sạch |
| N | di | số bước đi tối thiểu (BFS trên đồ thị `noi`) |

Trên lưới, mỗi "điểm phải ghé" là một **tập ô** (ví dụ mọi ô sàn sát bàn). Cách tính N:
- **1 robot:** lấy max trên các "chuỗi tập phải ghé" của từng việc, mỗi chuỗi tính bằng quy hoạch động: đường ngắn nhất lần lượt đi qua một ô của mỗi tập. Ví dụ món chưa gọi: robot → bàn → bếp → bàn.
- **Nhiều robot:** lấy max khoảng cách tới tập phải ghé, tính từ robot gần nhất.

Các loại action rời nhau và mỗi số hạng là cận dưới, nên heuristic admissible. Heuristic bỏ qua pin, nên đánh giá thấp khi pin ít. Đó là điểm để phân tích lỗi.

Kiểm chứng: `tests/test_nhahang.py` kiểm A* + heuristic này cho đúng độ dài tối ưu ở p01–p04 (8, 19, 24, 36; trùng BFS) và h(s0) không vượt tối ưu.

## 6. Kết quả sơ bộ (timeout 30 s, 1 lần chạy, máy sandbox)

Ô ghi `độ dài (số nút mở rộng)`; mọi kế hoạch tìm được đều qua validator.

| Bài | BFS | A*+h_max | **A*+h_domain** | FD LM-cut | WA*+h_FF | GBFS+h_FF | GBFS+h_domain | FD LAMA |
|---|---|---|---|---|---|---|---|---|
| p01 | 8 (46) | 8 (8) | **8 (8)** | 8 (9) | 8 | 8 | 8 | 8 |
| p02 | 19 (1.414) | 19 (362) | **19 (51)** | 19 (123) | 19 | 25 | 19 | 25 |
| p03 | 24 (13.045) | 24 (4.133) | **24 (351)** | 24 (851) | 27 | 27 | 29 | 25 |
| p04 | 36 (132.708) | 36 (39.213) | **36 (4.561)** | 36 (11.460) | 36 | 40 | 41 | 36 |
| p05 | 42 (1.631.095) | timeout | **42 (11.720)** | timeout | 49 | 49 | 53 | 46 |
| p06 | timeout | timeout | **46 (68.141)** | timeout | 50 | 50 | 48 | 50 |
| p07 | timeout | timeout | timeout | timeout | 69 | 96 | 78 | 69 |
| p08 | timeout | timeout | timeout | timeout | timeout | 107 | 88 | 92 |
| p09 | timeout | timeout | timeout | timeout | timeout | timeout | **116** | 145 |
| p10 | timeout | timeout | timeout | timeout | timeout | timeout | timeout | **163** |
| **Giải được** | 5/10 | 4/10 | **6/10** | 4/10 | 7/10 | 8/10 | 9/10 | 10/10 |

Nhận xét chính:
- **Bài tối ưu:** A* + heuristic riêng giải tối ưu tới p06, **vượt Fast Downward LM-cut** (dừng ở p04). Số nút mở ít hơn BFS 28–140 lần và ít hơn LM-cut khoảng 2,4 lần (p02–p04).
- **Bài lớn:** GBFS + heuristic riêng giải 9/10 và cho kế hoạch ngắn hơn LAMA ở p08, p09; chỉ LAMA giải được p10 (2 robot, 12 món, pin ít).
- Nguyên nhân thất bại ứng với 3 loại lỗi đề yêu cầu phân tích:
  - **Không gian trạng thái quá lớn:** lưới nhiều ô × nhiều mức pin × 2 robot.
  - **Heuristic thiếu thông tin:** h_domain bỏ qua pin nên A* hết giờ từ p07; h_max quá yếu (hết giờ từ p05).
  - **Mô hình sai:** lỗi `chua-goi` ở mục 3 và thí nghiệm N1–N4 (`results/model_error_nhahang/report.md`).

Chạy đánh giá đầy đủ:
```
python -m eval.runner --bench nhahang --timeout 300 --reps 3 --out results\results_nhahang.csv
python -m eval.report --csv results\results_nhahang.csv --out results\report_nhahang
```
