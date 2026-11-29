# Đề tài 6 — Lập kế hoạch hành động tự động bằng PDDL cho robot tự hành (Rovers)

> Học phần: Các hệ Cơ sở Tri thức nâng cao · Mã nguồn: thư mục `btl`
> Tài liệu mô tả bài toán, dữ liệu, kiến trúc hệ thống, thuật toán, thiết kế thực nghiệm, kết quả chạy sơ bộ, phân tích lỗi và cách chạy lại.

---

## 1. Đề bài và yêu cầu

| # | Yêu cầu của đề | Nhóm đáp ứng |
|---|---|---|
| 1 | Domain PDDL ≥ 8 hành động có precondition/effect rõ ràng | Domain **Rovers** (IPC 2023), **9 hành động** |
| 2 | ≥ 10 problem độ phức tạp tăng dần | **Bộ chính 10 bài** e03…e30 + **5 bài mở rộng** m01…m05, lấy từ IPC 2023 Learning Track |
| 3 | **Tự cài đặt** thuật toán tìm kiếm (Forward / Backward / A* + heuristic riêng miền) | Tự cài parser, grounding, **BFS, A\*, Weighted A\*, GBFS**, **6 heuristic** gồm heuristic riêng miền admissible |
| 4 | Sinh chuỗi hành động **tối ưu** | BFS, A* + h_max, **A* + heuristic riêng miền** (có test chứng minh) |
| 5 | So sánh Fast Downward hoặc Metric-FF | Fast Downward: `lama-first`, `astar(lmcut())` |
| 6 | Tỷ lệ giải trên 10 bài; so thời gian và độ dài kế hoạch với baseline | Coverage bộ chính, bảng thời gian/độ dài/số nút, bảng so với Fast Downward |
| 7 | Phân tích lỗi: thiếu heuristic / không gian trạng thái quá lớn / mô hình PDDL sai | Bảng tự động + mục 9 |
| 8 | Giải trình vì sao dùng PDDL thay vì code Python | Mục 10 |

---

## 2. Bài toán: Rovers

Một đội robot tự hành thám hiểm bề mặt hành tinh. Mỗi rover có thể được trang bị bộ phân tích đất, bộ phân tích đá, camera. Nhiệm vụ: thu thập dữ liệu khoa học rồi **gửi về trạm (lander)**.

Ràng buộc làm bài toán khó:
- Rover chỉ đi được giữa các điểm (waypoint) mà **chính nó** đi qua được (`can_traverse`) và nhìn thấy nhau (`visible`).
- Lấy mẫu cần **kho chứa (store) trống**; mỗi rover một kho, đầy thì phải `drop`.
- Chụp ảnh cần camera **đã hiệu chỉnh**; chụp xong là **mất hiệu chỉnh**, muốn chụp tiếp phải hiệu chỉnh lại ở chỗ nhìn thấy mục tiêu hiệu chỉnh.
- Dữ liệu nằm ở rover nào thì **chính rover đó** phải đi tới chỗ nhìn thấy lander để gửi.

Mục tiêu (goal) mỗi bài: một tập `communicated_soil_data`, `communicated_rock_data`, `communicated_image_data`.

**Vì sao chọn Rovers:** domain chuẩn của cuộc thi planning quốc tế, bộ problem năm 2023 đang được dùng trong các paper ICAPS 2025–2026; đáp ứng ≥ 8 hành động; chỉ dùng STRIPS + typing nên planner tự viết đọc trực tiếp được; có thể so sánh công bằng với Fast Downward và kết quả đã công bố.

---

## 3. Mô hình hoá PDDL (`domain/domain.pddl`)

Nguồn: https://github.com/ipc2023-learning/benchmarks (thư mục `rovers/`), giữ nguyên. So với bản IPC-2002, bản 2023 bỏ `available` và `channel_free` vì hành động thực hiện tuần tự.

### 3.1 Kiểu và vị từ
- **Types:** `rover`, `waypoint`, `store`, `camera`, `mode`, `lander`, `objective`
- **Vị từ tĩnh:** `can_traverse`, `visible`, `visible_from`, `at_lander`, `equipped_for_*`, `store_of`, `on_board`, `supports`, `calibration_target`
- **Vị từ động:** `at`, `empty`/`full`, `have_soil_analysis`, `have_rock_analysis`, `have_image`, `calibrated`, `at_soil_sample`, `at_rock_sample`, `communicated_*`

### 3.2 Chín hành động
| Hành động | Điều kiện chính | Hiệu ứng |
|---|---|---|
| `navigate` | rover ở y, đi được y → z, y nhìn thấy z | rover sang z |
| `sample_soil` / `sample_rock` | ở chỗ có mẫu, có bộ phân tích, store trống | có dữ liệu mẫu, store đầy, mẫu biến mất khỏi waypoint |
| `drop` | store đầy | store trống |
| `calibrate` | có camera, ở chỗ nhìn thấy mục tiêu hiệu chỉnh | camera đã hiệu chỉnh |
| `take_image` | camera đã hiệu chỉnh + hỗ trợ chế độ, ở chỗ nhìn thấy mục tiêu | có ảnh; **mất hiệu chỉnh** |
| `communicate_soil_data` / `_rock_data` / `_image_data` | rover có dữ liệu, đứng ở chỗ nhìn thấy lander | goal `communicated_*` đạt |

```lisp
(:action take_image
 :parameters (?r - rover ?p - waypoint ?o - objective ?i - camera ?m - mode)
 :precondition (and (calibrated ?i ?r) (on_board ?i ?r) (equipped_for_imaging ?r)
                    (supports ?i ?m) (visible_from ?o ?p) (at ?r ?p))
 :effect (and (have_image ?r ?o ?m) (not (calibrated ?i ?r))))
```

### 3.3 Điểm đáng phân tích về biểu diễn tri thức
1. **Tri thức tĩnh lớn hơn tri thức động:** bản đồ, trang bị, tầm nhìn đều tĩnh → grounding cắt được rất nhiều action vô nghĩa.
2. **Tài nguyên dạng "token":** store (trống/đầy) và hiệu chỉnh camera là tài nguyên dùng-rồi-tạo-lại; đây là chỗ heuristic delete relaxation đánh giá sai (bỏ delete ⇒ chụp bao nhiêu ảnh cũng chỉ cần hiệu chỉnh 1 lần).
3. **Dữ liệu gắn với rover:** không chuyền được dữ liệu giữa các rover ⇒ phải chọn đúng rover cho từng goal.
4. Phần tự biểu diễn tri thức của nhóm: domain **hospital-robot** (10 hành động, pin rời rạc, cửa khoá, thang máy) ở `appendix/hospital/`.

---

## 4. Bộ bài toán (`problems/`)

Bộ chính lấy cách đều 3 bài trong 30 bài `testing/easy` (độ khó tăng đều); bộ mở rộng là 5 bài đầu `testing/medium`.

| Bài | Nguồn | Rover | Waypoint | Objective | Goal | Fact | Action ground |
|---|---|---|---|---|---|---|---|
| e03 | easy/p03 | 1 | 4 | 1 | 7 | 34 | 58 |
| e06 | easy/p06 | 1 | 5 | 2 | 6 | 32 | 84 |
| e09 | easy/p09 | 2 | 5 | 3 | 2 | 54 | 172 |
| e12 | easy/p12 | 2 | 6 | 4 | 8 | 62 | 137 |
| e15 | easy/p15 | 2 | 7 | 5 | 13 | 78 | 278 |
| e18 | easy/p18 | 3 | 7 | 6 | 8 | 124 | 408 |
| e21 | easy/p21 | 3 | 8 | 7 | 11 | 133 | 447 |
| e24 | easy/p24 | 4 | 9 | 8 | 17 | 152 | 366 |
| e27 | easy/p27 | 4 | 10 | 9 | 19 | 181 | 1 007 |
| e30 | easy/p30 | 4 | 10 | 10 | 30 | 174 | 1 188 |
| m01 | medium/p01 | 5 | 15 | 15 | 42 | 308 | 3 701 |
| m02 | medium/p02 | 5 | 17 | 17 | 37 | 271 | 2 260 |
| m03 | medium/p03 | 5 | 20 | 20 | 66 | 396 | 4 055 |
| m04 | medium/p04 | 5 | 22 | 22 | 67 | 528 | 9 447 |
| m05 | medium/p05 | 5 | 25 | 25 | 87 | 461 | 10 001 |

Số fact / action ground đo sau grounding của planner nhóm (đã tỉa predicate tĩnh và relaxed reachability).

---

## 5. Kiến trúc và pipeline hệ thống

```text
PDDL (domain + problem IPC 2023)
   │
   ▼
[1] Parser ──► [2] Grounding ──► [3] Tìm kiếm ◄──► [4] Heuristic
(pddl_parser)   (grounding.py)    (search.py)       (heuristics.py)
                                       │
                                       ▼
                              [5] Kiểm tra kế hoạch (validate.py / VAL)
                                       │
                                       ▼
          [6] Thực nghiệm (runner.py) ──► [7] Báo cáo (report.py) ◄── Fast Downward (baseline)
```

| # | Giai đoạn | Script / lệnh | Đầu ra |
|---|---|---|---|
| 1 | Đọc PDDL | `planner/pddl_parser.py` | `Domain`, `Problem` |
| 2 | Grounding | `planner/grounding.py` | `Task`: fact, action cụ thể, bitmask |
| 3–4 | Tìm kiếm + heuristic | `python -m planner.plan domain\domain.pddl problems\e15.pddl --search astar --h domain` | kế hoạch, số nút, thời gian, h(s0) |
| 5 | Kiểm tra kế hoạch | `planner/validate.py` hoặc VAL | hợp lệ / bước vi phạm |
| 6 | Baseline | Fast Downward qua Docker (`FD_MODE=docker`) | kế hoạch LAMA, LM-cut |
| 6 | Chạy thực nghiệm | `python eval\runner.py --timeout 300 --reps 3` | `results/results.csv` |
| 7 | Báo cáo | `python eval\report.py` | `report.md`, `coverage.png`, `time.png`, `expanded.png` |
| — | Kiểm thử | `python -m pytest -q` | 32 test (16 Rovers + 16 phụ lục) |

### 5.1 Bên trong một lần giải
1. **Parser:** tách token, bỏ comment `;`, dựng cây S-expression, đọc types/predicates/actions (pre, add, del), objects/init/goal.
2. **Grounding:** xác định predicate tĩnh (không có trong effect nào); gán tham số bằng quay lui, kiểm literal tĩnh ngay khi đủ biến; relaxed reachability tới điểm bất động; đánh số fact động → bitmask; successor generator gắn mỗi action với precondition hiếm nhất.
3. **Tìm kiếm:** BFS (FIFO, kiểm tra đích khi sinh nút); A* / WA* / GBFS (heap khoá `(f, h, counter)`, mở lại nút khi g giảm); cắt nút có h = ∞; giới hạn thời gian và 5 triệu trạng thái để bảo vệ RAM.
4. **Heuristic:** gọi cho mỗi nút sinh ra (mục 6.3).
5. **Kiểm tra:** mô phỏng lại kế hoạch trên tập fact, độc lập với code grounding.

### 5.2 Runner
- Mỗi cặp (planner, bài) chạy trong process riêng; quá timeout thì kill → `timeout`; chạm giới hạn trạng thái → `node_limit`.
- Kế hoạch `solved` được kiểm bằng VAL (nếu có `VAL_PATH`) hoặc `validate.py`.
- Fast Downward: chạy qua Docker hoặc `fast-downward.py`, đọc `sas_plan` và số nút từ log.

---

## 6. Thuật toán tự cài đặt

### 6.1 Tìm kiếm
| Thuật toán | Lấy nút theo | Tối ưu? |
|---|---|---|
| BFS | nông nhất | Có (chi phí đơn vị) |
| A* | f = g + h | Có nếu h admissible |
| Weighted A* (w = 2) | f = g + 2h | Không; ≤ 2 × tối ưu nếu h admissible |
| GBFS | h | Không |

### 6.2 Heuristic độc lập miền
| Heuristic | Ý tưởng | Admissible |
|---|---|---|
| blind | 0 nếu là đích, ngược lại 1 | Có |
| goalcount | số goal chưa đạt | Có (ở Rovers: mỗi action đạt ≤ 1 goal) |
| h_max | bài relaxed (bỏ delete), chi phí = max điều kiện | Có |
| h_add | như h_max nhưng cộng | Không |
| h_FF | độ dài kế hoạch relaxed trích từ best supporter | Không |

### 6.3 Heuristic riêng miền Rovers (admissible)

h(s) = C + S + I + K + D + N

| Số hạng | Đếm gì | Vì sao là cận dưới |
|---|---|---|
| C | goal `communicated_*` chưa đạt | mỗi action communicate chỉ thêm đúng 1 goal |
| S | mẫu đất/đá cần mà chưa rover nào giữ | mỗi `sample_*` tạo đúng 1 dữ liệu mẫu |
| I | ảnh cần mà chưa rover nào có | mỗi `take_image` tạo đúng 1 ảnh |
| K | max(0, I − số camera đang hiệu chỉnh) | mỗi `take_image` tiêu 1 hiệu chỉnh, mỗi `calibrate` tạo 1 |
| D | max(0, S − số store đang trống) | mỗi `sample` tiêu 1 store trống, mỗi `drop` tạo 1 |
| N | max theo goal của số bước `navigate` tối thiểu của rover gần nhất làm trọn goal đó (BFS trên đồ thị `can_traverse ∧ visible` riêng từng rover, qua chỗ lấy mẫu / hiệu chỉnh / chụp tới chỗ nhìn thấy lander) | rover thu thập phải tự đi gửi; lấy **max** vì một chuyến có thể phục vụ nhiều goal |

Sáu loại action rời nhau ⇒ tổng các cận dưới vẫn là cận dưới ⇒ **admissible** ⇒ A* cho kế hoạch tối ưu.

**Kiểm chứng:**
- Test `test_domain_heuristic_admissible_and_optimal`: A* + h_domain cho đúng độ dài BFS và h(s0) ≤ h* trên 5 bài nhỏ.
- Đối chiếu thêm 8 bài testing/easy mà BFS giải được: độ dài trùng hoàn toàn.
- Ví dụ e15: h(s0) = **41** đúng bằng độ dài tối ưu ⇒ A* chỉ mở **41 nút**. So sánh: h_max(s0) = 4 ở e03 trong khi tối ưu = 23.

**Ví dụ tính tay vì sao delete relaxation yếu ở Rovers:** trong bài relaxed, `take_image` không xoá `calibrated` ⇒ hiệu chỉnh 1 lần là chụp được mọi ảnh; `navigate` không xoá `at` ⇒ rover "đứng ở mọi nơi đã đi qua". Vì vậy h_max chỉ thấy chuỗi dài nhất 3–6 bước, trong khi kế hoạch thật cần hàng chục bước.

---

## 7. Thiết kế thực nghiệm và đánh giá

### 7.1 Cấu hình so sánh
| Nhóm | Cấu hình | Vai trò |
|---|---|---|
| Không thông tin | `bfs`, `astar_blind` | mốc thấp nhất, tối ưu |
| Tối ưu có heuristic | `astar_hmax`, **`astar_domain`** | tối ưu; `astar_domain` là cấu hình tối ưu mạnh nhất |
| Không tối ưu | `astar_hadd`, `astar_hff`, `wastar_hff` (w = 2) | cân bằng tốc độ – chất lượng |
| Tham lam | `gbfs_hff`, `gbfs_domain` | nhanh nhất |
| Baseline ngoài | `fd_lama`, `fd_lmcut` | so với planner chuyên nghiệp (C++); `fd_lmcut` làm chuẩn độ dài tối ưu |

### 7.2 Điều kiện chạy
- Chính thức: timeout **300 s**, **3 lần lặp**, cùng một máy, ghi CPU/RAM.
- Bộ chính 10 bài để tính "tỷ lệ giải trên 10 bài"; 5 bài medium để đánh giá khả năng mở rộng và phân tích lỗi.

### 7.3 Chỉ số
| Chỉ số | Định nghĩa | Cột `results.csv` |
|---|---|---|
| Coverage | số bài `solved` và `valid` / số bài × 100% | `status`, `valid` |
| Thời gian | đọc PDDL → có kế hoạch (tách grounding / search) | `total_time`, `ground_time`, `search_time` |
| Số nút mở rộng | không phụ thuộc ngôn ngữ/phần cứng | `expanded` |
| Độ dài kế hoạch | số hành động | `plan_length` |
| Chất lượng | độ dài tốt nhất / độ dài của planner | tính trong `report.py` |
| Độ tối ưu | so với `fd_lmcut` hoặc `astar_domain` | so cột |

### 7.4 Đầu ra (`results/report/`)
`report.md` (bảng bộ bài, coverage bộ chính, coverage 15 bài, thời gian, độ dài, số nút, chất lượng, so với Fast Downward, bài thất bại + nguyên nhân), `coverage.png`, `time.png`, `expanded.png`.

---

## 8. Kết quả chạy sơ bộ

> Timeout **60 s**, 1 lần, máy 2 nhân, chưa có Fast Downward. Số chính thức: chạy `run_all.bat` (300 s × 3 lần, có FD).

### 8.1 Coverage bộ chính 10 bài
| Planner | Giải | Kế hoạch |
|---|---|---|
| wastar_hff | **10/10** | gần tối ưu |
| gbfs_domain | 9/10 | không tối ưu |
| gbfs_hff | 7/10 | không tối ưu |
| **astar_domain** | **6/10** | **tối ưu** |
| bfs, astar_blind, astar_hmax, astar_hadd, astar_hff | 3/10 | — |

Toàn bộ 15 bài: gbfs_domain 13/15, wastar_hff 11/15, gbfs_hff 8/15, astar_domain 6/15.

### 8.2 Tìm kiếm tối ưu: tác dụng của heuristic riêng miền
| Bài | Tối ưu | BFS | A* + h_max | A* + h_domain |
|---|---|---|---|---|
| e03 | 23 | 643 454 nút, 12,9 s | 364 175 nút, 21,7 s | **248 nút, 0,02 s** |
| e06 | 20 | 464 340 nút, 9,9 s | 205 324 nút, 19,0 s | **359 nút, 0,09 s** |
| e09 | 6 | 3 746 nút | 80 nút | **6 nút** |
| e12 | 30 | node_limit | timeout | 158 069 nút, 25,6 s |
| e15 | 41 | node_limit | timeout | **41 nút, 0,04 s** |
| e18 | 27 | node_limit | timeout | 14 535 nút, 7,1 s |
| e21–e30 | ? | node_limit | timeout | timeout |

### 8.3 Chất lượng kế hoạch (bài có tối ưu đã biết)
| Bài | Tối ưu | gbfs_domain | gbfs_hff | wastar_hff |
|---|---|---|---|---|
| e06 | 20 | 23 | 21 | 21 |
| e12 | 30 | 31 | — | 31 |
| e18 | 27 | 32 | 33 | 30 |

Bài lớn: gbfs_domain giải m05 (87 goal, 10 001 action ground) trong 4,9 s với 283 bước.

---

## 9. Phân tích lỗi

| Nhóm nguyên nhân (theo đề) | Hiện tượng | Ca minh hoạ | Hướng xử lý |
|---|---|---|---|
| **Không gian trạng thái quá lớn** | `node_limit` / `timeout` của mọi planner tối ưu | BFS, A* + blind chạm 5 triệu trạng thái từ e12; m03 không planner nào giải được trong 60 s | heuristic mạnh hơn, chấp nhận không tối ưu (WA*, GBFS) |
| **Thiếu heuristic đủ tốt** | cùng loại tìm kiếm nhưng heuristic khác thì giải được | A* + h_max hết giờ ở e12 trong khi A* + h_domain giải tối ưu; h_max(s0) = 4 so với tối ưu 23 vì delete relaxation bỏ qua việc mất hiệu chỉnh và di chuyển | heuristic riêng miền đếm tài nguyên "token" (K, D) và quãng đường (N) |
| Heuristic riêng miền còn yếu | A* + h_domain hết giờ từ e21 | N chỉ lấy max theo goal, bỏ qua việc một rover phải đi nối nhiều goal | cộng quãng đường theo từng rover (cần chứng minh lại admissible), hoặc dùng LM-cut |
| Heuristic đắt | GBFS + h_FF hết giờ ở e27, e30 mà WA* + h_FF giải được | mỗi lần tính h_FF duyệt 1 000+ action bằng Python | cache, preferred operators, viết lại bằng C++ |
| **Mô hình PDDL / parser sai** | `unsolvable` ở bài có nghiệm, hoặc VAL báo kế hoạch sai | Không xảy ra trên bộ Rovers (mọi kế hoạch hợp lệ). Ca có thật trong quá trình làm: parser ban đầu không đọc được bản IPC 2011 có `:action-costs`; domain phụ lục bệnh viện từng vô nghiệm vì pin không đủ đi-về | report tự gắn cờ "MÔ HÌNH / PARSER SAI"; đối chiếu với Fast Downward |

---

## 10. Vì sao dùng PDDL thay vì code Python trực tiếp

| Tiêu chí | PDDL + planner | Code Python riêng |
|---|---|---|
| Đổi bài toán | đổi file domain, planner giữ nguyên (cùng planner chạy Rovers và domain bệnh viện) | viết lại |
| Heuristic | tự sinh từ mô hình (h_max, h_add, h_FF, LM-cut) | phải tự thiết kế |
| Dùng lại / so sánh | chạy được Fast Downward, LAMA, so trực tiếp với kết quả IPC | không |
| Kiểm chứng | VAL độc lập | tự viết test |
| Tốc độ trên một miền cố định | chậm hơn | có thể nhanh hơn nhiều |
| Số học, thời gian | khó (cần PDDL 2.1) | tuỳ ý |

Kết luận: heuristic riêng miền (viết tay) mạnh nhất cho tìm kiếm tối ưu, nhưng PDDL cho phép có ngay h_FF/h_max dùng được cho mọi miền và so sánh công bằng với planner chuẩn.

---

## 11. Hạn chế và hướng phát triển
- Planner Python chậm hơn Fast Downward (C++) vài bậc; nên so thêm theo số nút.
- Heuristic riêng miền admissible nhưng chưa tính tương tác giữa các goal của cùng rover.
- Hướng phát triển: tự cài LM-cut, preferred operators, hỗ trợ `:action-costs`/numeric, chạy thêm Floortile (IPC 2023) để chứng minh tính tổng quát.

---

## 12. Cấu trúc mã nguồn và cách chạy

```text
btl/
├── domain/domain.pddl          # Rovers IPC 2023, 9 action
├── problems/                   # e03..e30 (bộ chính), m01..m05 (mở rộng)
├── planner/                    # parser, grounding, heuristics, search, validate, plan
├── eval/runner.py, report.py   # thực nghiệm + báo cáo
├── tests/                      # test_rovers.py, test_hospital.py, data/
├── appendix/hospital/          # domain tự thiết kế + generator + problem
├── results/                    # kết quả sơ bộ
└── setup_venv.bat, run_all.bat, Dockerfile, requirements.txt, README.md
```

```bat
setup_venv.bat
.venv\Scripts\activate
python -m planner.plan domain\domain.pddl problems\e15.pddl --search astar --h domain
run_all.bat
```

---

## 13. Tài liệu tham khảo chính
1. A. Taitler *et al.*, "The 2023 International Planning Competition," *AI Magazine*, vol. 45, no. 2, pp. 280–296, 2024, doi: 10.1002/aaai.12169.
2. D. Long and M. Fox, "The 3rd International Planning Competition: Results and analysis," *JAIR*, vol. 20, pp. 1–59, 2003.
3. S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed. Pearson, 2020.
4. D. McDermott *et al.*, "PDDL — The Planning Domain Definition Language," Yale CVC, Tech. Rep. CVC TR-98-003, 1998.
5. P. E. Hart, N. J. Nilsson, and B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," *IEEE Trans. Syst. Sci. Cybern.*, vol. 4, no. 2, pp. 100–107, 1968.
6. B. Bonet and H. Geffner, "Planning as heuristic search," *Artificial Intelligence*, vol. 129, no. 1–2, pp. 5–33, 2001.
7. J. Hoffmann and B. Nebel, "The FF planning system: Fast plan generation through heuristic search," *JAIR*, vol. 14, pp. 253–302, 2001.
8. M. Helmert, "The Fast Downward planning system," *JAIR*, vol. 26, pp. 191–246, 2006.
9. M. Helmert and C. Domshlak, "Landmarks, critical paths and abstractions: What's the difference anyway?" in *Proc. ICAPS*, 2009, pp. 162–169.
10. R. Howey, D. Long, and M. Fox, "VAL: Automatic plan validation, continuous effects and mixed initiative planning using PDDL," in *Proc. ICTAI*, 2004, pp. 294–301.

Danh sách đầy đủ và lộ trình học: `De6_Kien_thuc_nen_va_Papers.md`.
