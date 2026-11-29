# Đề 6 — Lập kế hoạch tự động bằng PDDL cho robot phục vụ nhà hàng

## Tài liệu học theo từng phần của project

Tài liệu này đi lần lượt qua từng phần của thư mục `btl`. Mỗi phần có bốn mục: **file nằm ở đâu**, **kiến thức nền**, **cách nhóm cài đặt**, và **câu hỏi hay gặp khi bảo vệ**. Mọi con số lấy từ lần chạy hiện tại: domain 11 hành động, 10 bài p01–p10, giới hạn 30 giây, 1 lần chạy.

---

## 0. Bản đồ project

| Phần | Thư mục / file | Kiến thức chính | Báo cáo | PPT |
|---|---|---|---|---|
| 1. Bài toán lập kế hoạch | — | mô hình trạng thái, giả định cổ điển, độ khó | 1.1, 1.3 | 1.1–1.7 |
| 2. PDDL và STRIPS | `nhahang/domain.pddl` | pre / add / del, domain tách khỏi problem | 1.3 | 2.3, 2.4 |
| 3. Domain nhà hàng | `nhahang/domain.pddl`, `nhahang/README.md` | mô hình hoá lưới, 11 hành động | 2.3 | 2.1, 2.2 |
| 4. Bộ sinh bài toán | `nhahang/gen_problem.py`, `nhahang/problems/` | sinh dữ liệu có kiểm soát | 2.4 | 2.5 |
| 5. Parser và grounding | `planner/pddl_parser.py`, `planner/grounding.py` | khởi tạo tham số, cắt tỉa, bitmask | 2.5.1 | 3.2 |
| 6. Tìm kiếm | `planner/search.py` | BFS, A*, WA*, GBFS | 1.4.1–1.4.2, 2.5.2 | 3.3 |
| 7. Heuristic | `planner/heuristics.py` | h_max, h_add, h_FF, heuristic riêng miền | 1.4.3, 2.5.3 | 3.4, 3.5 |
| 8. Kiểm chứng | `planner/validate.py` | mô phỏng kế hoạch trên domain gốc | 3.2 | 3.1 |
| 9. Fast Downward | `eval/runner.py` | SAS+, LAMA, LM-cut | 1.4.4, 3.6 | 4.1 |
| 10. Thực nghiệm | `eval/`, `results/` | độ phủ, số nút, thời gian, độ dài | 3.1–3.6 | 4.1, 4.2 |
| 11. Phân tích lỗi | `eval/model_error_experiment.py` | 3 nhóm nguyên nhân | 3.7 | 4.3 |
| 12. PDDL so với Python | — | lập trình khai báo và thủ tục | 2.7 | — |
| 13. Demo | `web/` | trực quan hoá kế hoạch | 2.8 | 4.4 |

**Thứ tự học đề xuất:** đọc phần 1 → 2 → 3, mở `domain.pddl` đọc song song; sau đó phần 5 → 6 → 7 (phần khó nhất, nên tính tay ví dụ p01); cuối cùng phần 10 → 11 và câu hỏi bảo vệ ở phần 14.

---

## 1. Bài toán lập kế hoạch tự động

### 1.1 Robot phục vụ làm việc ở hai mức

- **Mức chuyển động:** định vị, tránh vật cản, đi từ điểm A tới điểm B. Thường do ROS đảm nhận. Đề tài **giả định đã có**.
- **Mức nhiệm vụ (task planning):** quyết định **làm hành động nào, theo thứ tự nào**. Đây là phạm vi đề tài.

### 1.2 Mô hình trạng thái

Theo tutorial của Geffner và Bonet (IJCAI-16), một bài toán lập kế hoạch cổ điển xác định mô hình trạng thái **S(P) = ⟨S, s₀, S_G, A(s), f, c⟩**:

| Thành phần | Ý nghĩa | Trong nhà hàng |
|---|---|---|
| S | tập trạng thái hữu hạn | mọi tổ hợp vị trí robot, pin, khách, món, bàn, khay |
| s₀ | trạng thái đầu | khách chờ ở cửa, một số bàn bẩn, robot cạnh bếp, pin đầy |
| S_G | các trạng thái mục tiêu | mọi món đã phục vụ, mọi bàn sạch, khay trống |
| A(s) | hành động áp dụng được tại s | những hành động có tiền điều kiện đúng ở s |
| f(a, s) | hàm chuyển trạng thái | tất định: làm a ở s luôn ra đúng một s′ |
| c(a, s) | chi phí | = 1, nên tối ưu nghĩa là ít hành động nhất |

**Kế hoạch** là dãy π = ⟨a₁, …, aₙ⟩ đưa s₀ tới một trạng thái trong S_G.

**Giả định cổ điển:** quan sát đầy đủ, tất định, hữu hạn, hành động tuần tự, không có thời lượng. Vì vậy đề tài **không** mô hình khách đổi ý, thời gian nấu, người đi lại.

### 1.3 Lập kế hoạch khác lập lịch

| | Lập kế hoạch (planning) | Lập lịch (scheduling) |
|---|---|---|
| Câu hỏi | làm **hành động nào**, **thứ tự nào** | việc **đã biết** làm **khi nào**, bằng **tài nguyên nào** |
| Đầu ra | dãy hành động | thời điểm và phân công |
| Độ phức tạp | STRIPS: PSPACE-đầy đủ (Bylander 1994) | job-shop: NP-khó |

Đề tài là **lập kế hoạch**: không ai nói trước cho robot rằng phải dọn bát, lau bàn rồi mới xếp khách; bộ giải tự suy ra từ tiền điều kiện.

### 1.4 Vì sao bài toán khó

Số trạng thái là **tích** của nhiều thành phần: số ô × số mức pin × trạng thái từng khách × trạng thái từng món × trạng thái từng bàn × nội dung khay. Số nút BFS phải mở tăng khoảng **10 lần** mỗi bài:

| Bài | p01 | p02 | p03 | p04 | p05 | p06–p10 |
|---|---|---|---|---|---|---|
| Nút BFS mở | 46 | 1 385 | 12 758 | 124 177 | 1 568 246 | hết giờ |

Vì vậy mọi bộ lập kế hoạch thực tế đều cần **heuristic** để dẫn đường.

**Câu hỏi bảo vệ:** *"Đề tài này có phải lập lịch không?"* → Không. Giải thích bảng 1.3 và ví dụ dọn bàn.

---

## 2. STRIPS và PDDL

### 2.1 STRIPS

Một bài toán STRIPS là **Π = ⟨F, A, I, G⟩**:

- F: tập mệnh đề (fact), ví dụ `(o robot1 o-1-2)`;
- A: tập hành động, mỗi a có **pre(a)**, **add(a)**, **del(a)** ⊆ F;
- I ⊆ F: trạng thái đầu; G ⊆ F: mục tiêu.

Trạng thái là **tập các mệnh đề đúng**; mệnh đề không có trong tập thì sai (**giả định thế giới đóng**).

**Ngữ nghĩa:**

- a áp dụng được ở s ⇔ **pre(a) ⊆ s**;
- trạng thái mới **s′ = (s \ del(a)) ∪ add(a)**;
- s là mục tiêu ⇔ **G ⊆ s**.

### 2.2 PDDL

PDDL (McDermott 1998) là ngôn ngữ chuẩn của cuộc thi IPC để viết STRIPS có tham số. Hai file:

- **domain:** kiểu đối tượng, vị từ, lược đồ hành động. Viết **một lần**.
- **problem:** đối tượng cụ thể, `:init`, `:goal`. **Sinh tự động** cho từng bài.

Đọc một hành động:

```lisp
(:action lay-do-uong
  :parameters (?r - robot ?m - mon ?n - ngan ?c - cho)
  :precondition (and (o ?r ?c) (la-quay-bar ?c)
                     (do-uong ?m) (da-goi ?m)
                     (ngan-cua ?n ?r) (ngan-trong ?n))
  :effect (and (mon-tren ?m ?n)
               (not (ngan-trong ?n))
               (not (da-goi ?m))))
```

- `:parameters`: biến có kiểu, sẽ được thay bằng đối tượng cụ thể.
- `:precondition`: pre(a), mọi điều kiện phải đúng.
- `:effect`: phần không có `not` là add(a), phần có `not` là del(a).

**Câu hỏi bảo vệ:** *"Effect có `not` nghĩa là gì?"* → Là danh sách xoá: mệnh đề đó hết đúng sau hành động. Quên nó là lỗi mô hình kiểu N1 (phần 11).

---

## 3. Domain nhà hàng (`nhahang/domain.pddl`)

### 3.1 Mô hình hoá bằng lưới

Nhà hàng là lưới ô vuông. Mỗi ô **chứa đúng một thứ**:

```
##B######      #  tường        .  ô sàn (robot đi được)
D.......K      D  cửa          K  bếp
#.T.T.T.#      B  quầy bar     S  khu rửa
#.......S      C  trạm sạc     T  bàn
######C##
```

- Mỗi ô sàn là một đối tượng kiểu `cho`, tên `o-<hàng>-<cột>`.
- Hai ô sàn kề nhau (4 hướng) nối bằng `noi`.
- Robot **không đi vào** ô chức năng; robot **tương tác từ ô sàn kề bên**.

Cách làm này theo các miền lưới của IPC (Sokoban, VisitAll) và môi trường Overcooked-AI (Carroll và cộng sự, NeurIPS 2019).

### 3.2 Kiểu và vị từ

**Kiểu:** `robot`, `cho`, `ban`, `khach`, `mon`, `ngan`, `muc-pin`.

**Vị từ tĩnh** (chỉ có trong problem, không hành động nào đổi):

| Vị từ | Nghĩa |
|---|---|
| `noi c1 c2` | hai ô sàn kề nhau |
| `la-cua c`, `la-bep c`, `la-quay-bar c`, `la-khu-rua c`, `la-tram-sac c` | ô c kề cửa / bếp / quầy bar / khu rửa / trạm sạc |
| `ban-tai b c` | đứng ở ô c thì làm việc được với bàn b |
| `do-an m`, `do-uong m` | món m là đồ ăn (lấy ở bếp) hay đồ uống (lấy ở quầy bar) |
| `mon-cua m k` | món m do khách k gọi |
| `ngan-cua n r` | ngăn khay n thuộc robot r |
| `giam l1 l2`, `pin-day l` | thang pin: l2 = l1 − 1; mức đầy |

**Vị từ động:**

| Đối tượng | Vị từ |
|---|---|
| Robot | `o r c`, `pin r l`, `ranh-tay r`, `dang-dan r k` |
| Ô sàn | `trong c` (ô không có robot nào) |
| Khách | `khach-cho k`, `khach-ngoi k b` |
| Bàn | `ban-trong b`, `ban-sach b`, `co-bat-ban b`, `da-don b` |
| Món | `chua-goi m`, `da-goi m`, `mon-tren m n`, `da-phuc-vu m` |
| Khay | `ngan-trong n`, `bat-ban-tren n` |

### 3.3 Mười một hành động

| # | Hành động | Tiền điều kiện chính | Thêm | Xoá |
|---|---|---|---|---|
| 1 | `di` | ở A, A kề B, **B trống**, pin l, l giảm được | ở B, pin l−1, A trống | ở A, pin l, B trống |
| 2 | `don-khach` | ở ô kề cửa, khách chờ, rảnh tay | đang dẫn khách | khách chờ, rảnh tay |
| 3 | `xep-ban` | ở ô kề bàn, đang dẫn, bàn **trống và sạch** | khách ngồi, rảnh tay | đang dẫn, bàn trống |
| 4 | `nhan-order` | ở ô kề bàn, khách ngồi, món chưa gọi | đã gọi | chưa gọi |
| 5 | `lay-do-an` | ở ô **kề bếp**, món là **đồ ăn**, đã gọi, ngăn trống | món trên ngăn | ngăn trống, đã gọi |
| 6 | `lay-do-uong` | ở ô **kề quầy bar**, món là **đồ uống**, đã gọi, ngăn trống | món trên ngăn | ngăn trống, đã gọi |
| 7 | `phuc-vu` | ở ô kề bàn, khách ngồi, món trên ngăn | đã phục vụ, ngăn trống | món trên ngăn |
| 8 | `don-bat` | ở ô kề bàn, bàn có bát bẩn, ngăn trống | bát trên ngăn, bàn đã dọn | có bát bẩn, ngăn trống |
| 9 | `tra-bat` | ở ô kề khu rửa, ngăn chứa bát | ngăn trống | bát trên ngăn |
| 10 | `lau-ban` | ở ô kề bàn, bàn đã dọn | bàn sạch | đã dọn |
| 11 | `sac-pin` | ở ô kề trạm sạc, pin l | pin đầy | pin l |

**Hai ràng buộc chung** (không ghi lặp trong bảng):

- Trừ `di` và `xep-ban`, **mọi hành động đều cần `ranh-tay`**: khi đang dẫn khách, robot chỉ được đi và xếp khách vào bàn.
- `di` chỉ đi vào ô **`trong`**: mỗi ô sàn có tối đa một robot; hai robot không đứng chung ô, không đi xuyên qua nhau.

### 3.4 Chuỗi phụ thuộc và tài nguyên

- **Phục vụ:** `don-khach → xep-ban → nhan-order → lay-do-an | lay-do-uong → phuc-vu`
- **Dọn bàn:** `don-bat → lau-ban → xep-ban` (bàn bẩn chặn luôn việc xếp khách)
- **Trả bát:** `don-bat → tra-bat`
- **Tài nguyên ngăn khay:** bị chiếm bởi `lay-do-an`, `lay-do-uong`, `don-bat`; giải phóng bởi `phuc-vu`, `tra-bat`.
- **Tài nguyên pin:** mỗi `di` trừ 1 mức; `sac-pin` nạp đầy.

### 3.5 Các quyết định mô hình hoá (giải thích được khi bảo vệ)

1. **Pin rời rạc thành mức** `l0 … lN` nối bằng `giam`. Nhờ vậy chỉ cần `:strips :typing`, không cần PDDL số học (`:numeric-fluents`), nên chạy được với mọi planner STRIPS.
2. **Tách `lay-do-an` và `lay-do-uong`.** Bếp và quầy bar là hai nơi khác nhau, mỗi món chỉ lấy được ở đúng nơi của nó. Khai báo bằng `do-an`/`do-uong` và `la-bep`/`la-quay-bar` để mô hình đọc thẳng ra được.
3. **`chua-goi` và `da-goi` là hai vị từ riêng.** Nếu chỉ có `da-goi`, sau `lay-do-*` xoá `da-goi`, robot lại `nhan-order` được lần nữa và lấy món hai lần (lỗi N3).
4. **`ranh-tay`** ngăn robot dẫn hai nhóm khách cùng lúc.
5. **Một ngăn chứa một món hoặc một chồng bát** buộc bộ giải tự quyết bưng mấy món một chuyến và có thu bát trên đường về không.
6. **Đang dẫn khách thì chỉ được đi và xếp bàn.** Phiên bản trước chỉ `don-khach` kiểm tra `ranh-tay`. Ở kế hoạch tối ưu p06, robot đón khách rồi, trong lúc khách còn đi theo, lần lượt dọn bát, lau bàn, đi sạc pin và trả bát, khoảng 15 bước sau mới xếp khách. Kế hoạch hợp lệ theo mô hình nhưng phi thực tế. Sửa: thêm `(ranh-tay ?r)` vào tiền điều kiện của 8 hành động còn lại.
7. **Mỗi ô tối đa một robot.** Phiên bản trước để hai robot xuất phát cùng ô và đi xuyên qua nhau. Sửa: vị từ `trong`, `di` yêu cầu ô đích trống; bộ sinh cho mỗi robot một ô xuất phát riêng.

Hai lỗi 6 và 7 là **thiếu tiền điều kiện**: planner không báo gì, chỉ khi xem kế hoạch trên demo mới lộ ra. Đây là lý do cần trực quan hoá kế hoạch.

**Câu hỏi bảo vệ:**

- *"Sao không dùng số thực cho pin?"* → Ý 1.
- *"Quầy bar khác bếp thế nào trong mô hình?"* → Ý 2: hai hành động lấy món riêng, điều kiện vị trí và loại món khác nhau, hiệu ứng giống nhau.
- *"Đề có yêu cầu quầy bar không?"* → Không; đề chỉ yêu cầu robot dịch vụ, ≥ 8 hành động. Nhà hàng, bếp, bar, pin, khay là nhóm tự thiết kế.
- *"Robot có vừa dẫn khách vừa nhận order được không?"* → Không. Ý 6.

### 3.6 Hai robot được lập kế hoạch thế nào

- **Không có bộ phân việc riêng.** Robot là tham số `?r` của mọi hành động; bộ giải tự chọn robot nào làm việc nào trong lúc tìm kiếm. Việc chia việc là kết quả của tìm kiếm, không phải luật viết sẵn.
- **Kế hoạch là một dãy tuần tự** xen kẽ hành động của hai robot, ví dụ `di robot1 …`, `di robot2 …`, `lay-do-an robot1 …`. Kế hoạch không nói hành động nào chạy cùng lúc.
- **Tối ưu theo tổng số hành động** của cả hai robot, không theo thời gian hoàn thành (makespan). Vì vậy về lý thuyết, kế hoạch tối ưu có thể giao gần hết việc cho một robot.
- **Ví dụ p09** (GBFS + h_riêng): 123 hành động, robot1 làm 57, robot2 làm 66. Nếu xếp lại theo quan hệ phụ thuộc (hành động sau cần mệnh đề hành động trước tạo ra, hoặc hai hành động tranh cùng tài nguyên) để hai robot chạy song song, chỉ cần **84 bước thời gian** thay vì 123.
- **Muốn tối ưu thời gian thật** cần một trong hai hướng: hậu xử lý thành kế hoạch thứ tự bộ phận rồi lập lịch song song; hoặc dùng PDDL 2.1 với hành động có thời lượng và planner thời gian (OPTIC, TFD) để cực tiểu makespan. Cả hai nằm ngoài phạm vi đề và được nêu ở phần hướng phát triển.

Đây chính là chỗ **lập kế hoạch** và **lập lịch** gặp nhau: lập kế hoạch chọn hành động và thứ tự logic; lập lịch quyết định thời điểm và chạy song song.

---

## 4. Bộ sinh bài toán (`nhahang/gen_problem.py`)

### 4.1 Cách sinh

1. `make_map(n_ban)` dựng bản đồ ký tự: cửa bên trái, bếp bên phải, quầy bar ở tường trên, khu rửa và trạm sạc phía dưới; bàn xếp 1 hàng nếu ≤ 3 bàn, 2 hàng nếu nhiều hơn, luôn có lối đi.
2. Mỗi ô `.` thành đối tượng `cho`; sinh `noi` cho mọi cặp ô kề.
3. Sinh `la-cua`, `la-bep`, `la-quay-bar`, `la-khu-rua`, `la-tram-sac`, `ban-tai` cho các ô kề vật.
4. Mỗi món ngẫu nhiên là đồ uống với xác suất 0,3 (`--do-uong`), còn lại là đồ ăn.
5. Chọn ngẫu nhiên các bàn bẩn; robot đứng cạnh bếp (mỗi robot một ô riêng), pin đầy; mọi ô sàn còn lại là `trong`.
6. Ghi bản đồ ký tự ở đầu file (dòng `;; |`) để demo vẽ đúng từng ô.

**Seed cố định bằng số thứ tự bài** → chạy lại ra đúng file, ai cũng kiểm tra được.

### 4.2 Mười bài toán

| Bài | Lưới | Bàn | Khách | Món/khách | Ngăn | Bàn bẩn | Pin | Robot | Món ở bar | Hành động ground |
|---|---|---|---|---|---|---|---|---|---|---|
| p01 | 5×5 | 1 | 1 | 1 | 1 | 0 | 30 | 1 | 1/1 | 525 |
| p02 | 5×7 | 2 | 1 | 2 | 1 | 0 | 30 | 1 | 0/2 | 914 |
| p03 | 5×7 | 2 | 1 | 2 | 2 | 1 | 30 | 1 | 1/2 | 946 |
| p04 | 5×9 | 3 | 2 | 1 | 2 | 1 | 30 | 1 | 0/2 | 1 347 |
| p05 | 5×9 | 3 | 2 | 2 | 2 | 1 | 30 | 1 | 1/4 | 1 423 |
| p06 | 7×7 | 4 | 2 | 2 | 2 | 2 | **16** | 1 | 2/4 | 1 045 |
| p07 | 7×7 | 4 | 3 | 2 | 3 | 2 | 40 | 1 | 2/6 | 2 449 |
| p08 | 7×9 | 5 | 3 | 2 | 3 | 3 | **20** | 1 | 4/6 | 2 153 |
| p09 | 7×9 | 6 | 4 | 2 | 2 | 3 | 40 | **2** | 2/8 | 6 982 |
| p10 | 7×9 | 6 | 4 | 3 | 3 | 3 | 24 | **2** | 4/12 | 5 992 |

Độ khó tăng theo năm trục: kích thước lưới, số khách/món, số bàn bẩn, pin hạn chế (p06, p08 phải ghé sạc), số robot.

**Thực tế lấy dữ liệu thế nào?** Trong hệ thật, bản đồ lấy từ sơ đồ nhà hàng hoặc bản đồ SLAM của robot, còn khách và order lấy từ hệ thống POS. Bộ sinh thay thế phần này để có dữ liệu kiểm soát được độ khó, giống cách các bộ benchmark IPC dùng generator (repo `AI-Planning/pddl-generators`).

---

## 5. Parser và grounding (`planner/pddl_parser.py`, `planner/grounding.py`)

### 5.1 Phân tích cú pháp

PDDL là biểu thức S (như Lisp). Parser đọc thành cây lồng nhau, rồi dựng lược đồ hành động có kiểu.

### 5.2 Grounding

Bộ giải không làm việc trực tiếp với lược đồ có biến. **Grounding** thay mỗi tham số bằng mọi đối tượng cùng kiểu.

Ví dụ `di(?r, ?tu, ?den, ?l1, ?l2)` ở p01: 1 robot × 8² ô × 31² mức pin = **61 504** tổ hợp. Phần lớn vô nghĩa (hai ô không kề, hai mức pin không liền nhau).

**Hai kỹ thuật cắt tỉa:**

1. **Vị từ tĩnh:** nếu tiền điều kiện chứa `noi`, `giam`, `la-bep`, `do-an`… mà sai trong `:init`, loại ngay, vì không hành động nào làm nó đúng được.
2. **Khả đạt nới lỏng:** lan truyền từ `:init`, bỏ qua danh sách xoá; hành động có tiền điều kiện không bao giờ đạt được thì loại.

Kết quả p01: **525** hành động cụ thể, **58** mệnh đề động.

### 5.3 Biểu diễn trạng thái bằng bitmask

Mỗi mệnh đề động được đánh số 0…|F|−1. Một trạng thái là **một số nguyên Python**, bit i = 1 nghĩa là mệnh đề i đúng. Khi đó:

- kiểm tra pre(a) ⊆ s: `s & pre == pre`;
- áp dụng a: `(s & ~del) | add`;
- kiểm tra mục tiêu: `s & G == G`.

Ưu điểm: so sánh, băm (cho tập đóng) và sinh trạng thái con đều rất nhanh.

**Câu hỏi bảo vệ:** *"Grounding làm gì, sao cần?"* → Biến lược đồ có tham số thành hành động cụ thể; cắt tỉa bằng vị từ tĩnh giảm từ hàng chục nghìn tổ hợp xuống vài trăm.

---

## 6. Thuật toán tìm kiếm (`planner/search.py`)

### 6.1 Sơ đồ chung

```
OPEN ← {s₀}; CLOSED ← ∅
while OPEN ≠ ∅:
    n ← chọn(OPEN)
    if G ⊆ s(n): return đường đi tới n
    if s(n) ∈ CLOSED: continue
    CLOSED ← CLOSED ∪ {s(n)}
    for a ∈ A với pre(a) ⊆ s(n):
        OPEN ← OPEN ∪ {con(n, a)}
return vô nghiệm
```

Các thuật toán chỉ khác nhau ở **hàm chọn**. Ký hiệu: g(n) = số hành động từ s₀ tới n; h(n) = ước lượng số hành động còn lại; h* = giá trị thật; C* = độ dài kế hoạch tối ưu.

| Thuật toán | Chọn nút có | Tối ưu? |
|---|---|---|
| **BFS** | độ sâu nhỏ nhất (FIFO) | có (chi phí đơn vị) |
| **A\*** | f = g + h nhỏ nhất | có, **nếu h chấp nhận được** (h ≤ h*) |
| **Weighted A\*** | f = g + W·h, W = 2 | không; độ dài ≤ W·C* nếu h chấp nhận được |
| **GBFS** | h nhỏ nhất | không |

### 6.2 Vì sao A\* với h chấp nhận được cho kế hoạch tối ưu

Giả sử A\* trả về kế hoạch có độ dài C > C*. Khi đó trên đường tối ưu luôn còn một nút n′ trong OPEN với f(n′) = g(n′) + h(n′) ≤ g(n′) + h*(n′) = C* < C. Vì A\* luôn lấy nút có f nhỏ nhất, nó phải lấy n′ trước nút mục tiêu có f = C. Mâu thuẫn. ∎

### 6.3 Đánh đổi

- BFS và A\* phải **chứng minh** không còn kế hoạch ngắn hơn, nên mở mọi nút có f < C*. Số nút tăng theo cấp số nhân.
- GBFS lao thẳng theo h, mở ít nút, nhưng kế hoạch có thể dài.
- WA\* nằm giữa: nhanh hơn A\*, có cận chất lượng.

**Câu hỏi bảo vệ:** *"A\* có tối ưu không?"* → Chỉ khi h chấp nhận được. h_add, h_FF không chấp nhận được nên dùng với A\* sẽ không bảo đảm tối ưu; vì vậy nhóm chỉ ghép A\* với h_max và h_riêng.

---

## 7. Heuristic (`planner/heuristics.py`)

### 7.1 Nới lỏng xoá (delete relaxation)

Bỏ danh sách del của mọi hành động, được bài toán **P⁺**: mệnh đề đã đúng thì đúng mãi. P⁺ dễ hơn P nhiều và dùng để ước lượng.

### 7.2 h_max và h_add (Bonet và Geffner)

Chi phí đạt mệnh đề p từ s:

- h(p; s) = 0 nếu p ∈ s
- h(p; s) = min trên các a có p ∈ add(a) của [1 + h(pre(a); s)]

Chi phí của một tập C:

- **h_max**(C; s) = max của h(q; s) với q ∈ C → **chấp nhận được**, nhưng yếu;
- **h_add**(C; s) = tổng h(q; s) với q ∈ C → nhiều thông tin hơn, **không** chấp nhận được (cộng trùng các bước dùng chung).

### 7.3 h_FF (Hoffmann và Nebel)

Dựng đồ thị lập kế hoạch nới lỏng tới khi đạt G, rồi truy ngược lấy một **kế hoạch nới lỏng**; h_FF = số hành động khác nhau trong kế hoạch đó. Không chấp nhận được, nhưng dẫn đường tốt cho GBFS và WA\*. Đắt: mỗi nút phải duyệt mọi hành động ground (gần 7 000 ở p09).

### 7.4 Ví dụ tính tay trên p01

Robot ở o-1-3 cạnh bếp, khách ở cửa, món là đồ uống lấy ở o-1-2:

| Mệnh đề | h_max | h_add |
|---|---|---|
| `o robot1 o-1-3` | 0 | 0 |
| `o robot1 o-1-1` | 2 | 2 |
| `dang-dan robot1 khach1` | 3 | 3 |
| `khach-ngoi khach1 ban1` | 4 | 5 |
| `da-goi mon1` | 5 | 7 |
| `mon-tren mon1 ngan1` | 6 | 9 |
| **`da-phuc-vu mon1`** | **7** | **16** |

So với h* = 8: h_max = h_FF = 7 (thấp hơn vì trong P⁺ robot "ở" mọi ô đã đi qua, không tính bước quay lại); h_add = 16 vượt h*; h_riêng = 8, đúng bằng h*.

### 7.5 Heuristic riêng miền

**h(s) = PV + LM + NO + DK + XB + DB + TB + LB + N**

| Số hạng | Hành động | Cận dưới đếm được |
|---|---|---|
| PV | `phuc-vu` | món chưa phục vụ |
| LM | `lay-do-an`, `lay-do-uong` | món chưa phục vụ và chưa trên khay |
| NO | `nhan-order` | món còn `chua-goi` |
| DK | `don-khach` | khách còn chờ |
| XB | `xep-ban` | khách chưa ngồi |
| DB | `don-bat` | bàn còn bát bẩn |
| TB | `tra-bat` | chồng bát trên bàn hoặc trên khay |
| LB | `lau-ban` | bàn chưa sạch |
| N | `di` | cận dưới số bước đi |

**Cách tính N:** với mỗi việc còn lại, xác định dãy **tập ô** robot bắt buộc phải ghé. Ví dụ đồ uống chưa gọi của khách đã ngồi: tập ô kề bàn → tập ô kề quầy bar → tập ô kề bàn. Độ dài đường ngắn nhất đi lần lượt qua các tập được tính bằng **quy hoạch động** trên khoảng cách BFS giữa các ô:

cur(x) = min trên y của [cur(y) + d(y, x)], với x chạy trên tập kế tiếp.

N = max theo các việc (một robot); nhiều robot thì lấy max của khoảng cách nhỏ nhất từ một robot bất kỳ.

**Vì sao chấp nhận được:** các số hạng đếm những **loại hành động rời nhau**, mỗi số hạng không vượt số hành động loại đó còn phải làm; N không vượt số bước đi thực tế vì mọi kế hoạch phải đi qua dãy tập ô đó. Tổng ≤ h*.

**Hạn chế:** bỏ qua pin và số ngăn khay, nên ước lượng thấp ở bài pin ít (p06, p08) và bài nhiều robot.

### 7.6 Giá trị tại trạng thái đầu

| Bài | p01 | p02 | p03 | p04 | p05 | p06 |
|---|---|---|---|---|---|---|
| h_riêng(s₀) | 8 | 13 | 17 | 23 | 26 | 30 |
| h* | 8 | 19 | 24 | 36 | 42 | 46 |

**Câu hỏi bảo vệ:** *"Chứng minh heuristic chấp nhận được?"* → Lập luận ở 7.5, kèm bằng chứng thực nghiệm: độ dài kế hoạch của A\* + h_riêng trùng với FD A\* + LM-cut trên mọi bài cả hai cùng giải (p01–p05).

---

## 8. Kiểm chứng kế hoạch (`planner/validate.py`)

Bộ kiểm chứng đọc lại **domain gốc** bằng parser, rồi mô phỏng từng bước của kế hoạch: kiểm tra tiền điều kiện, áp dụng hiệu ứng, cuối cùng kiểm tra mục tiêu. Nó **độc lập với bitmask** của bộ giải, nên bắt được cả lỗi cài đặt lẫn lỗi mô hình. Vai trò giống VAL (Howey và cộng sự 2004), công cụ chuẩn của IPC.

Mọi kế hoạch trong thực nghiệm, kể cả của Fast Downward, đều qua bộ kiểm chứng.

---

## 9. Fast Downward (baseline)

### 9.1 Kiến trúc

1. **Translator:** grounding, rồi tìm **bất biến** (ví dụ "robot ở đúng một ô", "pin đúng một mức") và gộp thành **biến nhiều giá trị**: biểu diễn **SAS+**. Trạng thái gọn hơn nhiều so với bitmask.
2. **Search:** C++, nhiều thuật toán và heuristic.

Cài qua pip: gói `up-fast-downward`, không cần Docker.

### 9.2 LAMA (cấu hình `lama-first`)

- Kết hợp **h_FF** với **heuristic landmark**. Landmark là mệnh đề mà **mọi** kế hoạch đều phải đi qua, ví dụ `khach-ngoi khach1 ban1`, `da-goi mon1`. Miền nhà hàng có rất nhiều landmark.
- **Hai hàng đợi luân phiên** (FF và landmark): khi một heuristic rơi vào vùng phẳng, heuristic kia kéo ra.
- **Preferred operators:** ưu tiên các hành động nằm trong kế hoạch nới lỏng.
- **Lazy evaluation:** chỉ tính heuristic khi lấy nút ra khỏi hàng đợi.
- **Không tối ưu:** dừng ở kế hoạch đầu tiên.

### 9.3 LM-cut

Heuristic **chấp nhận được** mạnh (Helmert và Domshlak 2009): lặp lại việc tìm một "lát cắt" landmark hành động trong P⁺, cộng chi phí nhỏ nhất của lát cắt, trừ chi phí đó khỏi các hành động. Dùng với A\* để tìm kế hoạch tối ưu.

### 9.4 Vì sao LAMA nhanh hơn hẳn

1. **Không cần tối ưu**: chỉ cần một kế hoạch.
2. **Heuristic hợp miền**: landmark nắm đúng chuỗi việc bắt buộc.
3. **C++ và SAS+**: mỗi nút nhanh hơn Python 10–100 lần.

Đổi lại, kế hoạch có thể dài hơn: p05 là 46 bước so với 42 tối ưu; p08 là 136 bước so với 92 của GBFS + h_riêng.

---

## 10. Thực nghiệm (`eval/runner.py`, `eval/report.py`, `results/`)

### 10.1 Thiết lập

- 8 cấu hình: BFS, A\* + h_max, A\* + h_riêng, FD A\* + LM-cut (nhóm **tối ưu**); WA\* + h_FF, GBFS + h_FF, GBFS + h_riêng, FD LAMA (nhóm **không tối ưu**).
- Giới hạn 30 giây mỗi lần chạy, 1 lần chạy (**số liệu sơ bộ**). Thiết lập chính thức là 300 giây × 3 lần (`scripts\2_run_all.bat`).
- Chỉ số: **độ phủ** (số bài giải được và hợp lệ), **độ dài kế hoạch**, **số nút mở rộng**, **thời gian**.

### 10.2 Độ phủ (trên 10 bài)

| Nhóm tối ưu | Giải | Nhóm không tối ưu | Giải |
|---|---|---|---|
| A\* + h_riêng | **6** | FD LAMA | **10** |
| FD A\* + LM-cut | 5 | GBFS + h_riêng | 9 |
| BFS | 5 | GBFS + h_FF | 8 |
| A\* + h_max | 4 | WA\* + h_FF | 7 |

### 10.3 Kết quả chi tiết (độ dài / số nút / thời gian; TO = hết giờ)

| Bài | BFS | A\* + h_max | A\* + h_riêng | FD LM-cut | GBFS + h_riêng | FD LAMA |
|---|---|---|---|---|---|---|
| p01 | 8 / 46 | 8 / 8 | 8 / 8 | 8 / 9 | 8 / 8 | 8 / 8 |
| p02 | 19 / 1 385 | 19 / 356 | 19 / 51 | 19 / 123 | 19 / 49 | 25 / 39 |
| p03 | 24 / 12 758 | 24 / 3 955 | 24 / 351 | 24 / 847 | 29 / 362 | 27 / 62 |
| p04 | 36 / 124 177 / 1,7 s | 36 / 36 275 / 17,7 s | 36 / 4 445 / 0,30 s | 36 / 10 615 / 3,8 s | 41 / 696 | 36 / 86 |
| p05 | 42 / 1 568 246 / 20,7 s | TO | 42 / 11 203 / 0,76 s | 42 / 55 039 / 23,7 s | 53 / 976 | 46 / 1 152 |
| p06 | TO | TO | 46 / 62 942 / 6,5 s | TO | 48 / 487 | 50 / 9 375 |
| p07 | TO | TO | TO | TO | 78 / 2 283 | 70 / 795 |
| p08 | TO | TO | TO | TO | 92 / 2 408 / 0,40 s | 136 / 19 154 / 1,16 s |
| p09 | TO | TO | TO | TO | 123 / 73 403 / 10,2 s | 118 / 7 974 / 1,4 s |
| p10 | TO | TO | TO | TO | TO | 159 / 36 898 / 3,5 s |

### 10.4 Cách đọc kết quả

- **So trong cùng nhóm.** LAMA giải nhiều nhất vì không cần tối ưu; không so LAMA với A\*.
- **Nhóm tối ưu:** A\* + h_riêng (Python) giải 6 bài, hơn FD A\* + LM-cut (C++) 5 bài. Ở p05 mở ít nút hơn khoảng 5 lần (11 203 so với 55 039) và nhanh hơn khoảng 31 lần (0,76 s so với 23,7 s). Lý do: tri thức miền trong heuristic.
- **Độ dài trùng nhau** giữa A\* + h_riêng và LM-cut trên p01–p05: hai bộ giải độc lập cùng cho độ dài tối ưu.
- **Nhóm không tối ưu:** không cấu hình nào luôn cho kế hoạch ngắn hơn: GBFS + h_riêng ngắn hơn LAMA ở p08 (92 so với 136), LAMA ngắn hơn ở p09 (118 so với 123). GBFS + h_riêng không giải được p10.

---

## 11. Phân tích lỗi (`eval/model_error_experiment.py`)

Đề yêu cầu phân tích theo ba nhóm nguyên nhân.

### 11.1 Không gian trạng thái quá lớn

- **Dấu hiệu:** số nút tăng theo cấp số nhân, hết giờ dù heuristic chấp nhận được.
- **Bằng chứng:** BFS mở 1,57 triệu nút ở p05 và hết giờ từ p06; A\* + h_max hết giờ từ p05; FD LM-cut từ p06; A\* + h_riêng từ p07.
- **Nguyên nhân gốc:** số trạng thái là tích của ô × pin × trạng thái khách, món, bàn; hai robot thêm số cách chia việc.

### 11.2 Heuristic thiếu thông tin

- **Dấu hiệu:** mở rất nhiều nút mà vẫn không tìm ra, hoặc tính mỗi nút quá đắt.
- **Bằng chứng:** h_max chỉ lấy mục tiêu đắt nhất nên A\* + h_max mở gấp khoảng 8 lần A\* + h_riêng ở p04. GBFS + h_riêng mở 485 400 nút ở p10 mà không ra kế hoạch (bỏ qua pin và khay, nhiều trạng thái cùng giá trị h). GBFS + h_FF hết giờ ở p09 dù chỉ mở vài nghìn nút, vì mỗi lần tính h_FF duyệt gần 7 000 hành động.

### 11.3 Mô hình PDDL sai

Nhóm cố ý sửa domain theo 4 kiểu, giải trên domain sai, kiểm chứng trên domain gốc:

| Lỗi | Sửa gì | Triệu chứng |
|---|---|---|
| **N1** quên hiệu ứng xoá | `lay-do-an`, `lay-do-uong` không xoá `ngan-trong` | một ngăn chở nhiều món; kế hoạch **ngắn bất thường** (p02: 17 so với 19), bộ kiểm chứng **bác bỏ** |
| **N2** thiếu tiền điều kiện | `xep-ban` bỏ `ban-sach` | không lộ trên p02–p05 (kế hoạch vẫn hợp lệ) — **lỗi tiềm ẩn** |
| **N3** thiếu vị từ | bỏ `chua-goi` | order lại được; kế hoạch vẫn hợp lệ trên p02–p05 — **lỗi tiềm ẩn** |
| **N4** quên hiệu ứng thêm | `lau-ban` không tạo `ban-sach` | bài có bàn bẩn **báo vô nghiệm** (từ p03) |

**Bài học:** lỗi mô hình có ba dạng triệu chứng — kế hoạch sai (bắt được bằng kiểm chứng), báo vô nghiệm (đáng ngờ khi bài rõ ràng giải được), và lỗi tiềm ẩn (cần bộ bài thử phủ đủ trường hợp).

---

## 12. Vì sao dùng PDDL thay vì viết code Python giải trực tiếp

| Tiêu chí | PDDL + planner | Code Python thủ tục |
|---|---|---|
| Tri thức | khai báo tường minh, đọc được, kiểm chứng được | lẫn trong luồng điều khiển `if/else` |
| Thay đổi luật | sửa vài dòng trong domain | sửa logic ở nhiều chỗ |
| Thêm tình huống | thêm problem, bộ giải tự tìm thứ tự | phải lường trước mọi tổ hợp |
| Thuật toán | dùng lại được cho mọi domain (đã thử Rovers, Barman) | chỉ dùng cho một bài |
| Công cụ | so được với Fast Downward, kiểm chứng bằng VAL | phải tự viết mọi thứ |
| Hiệu năng | planner tổng quát có thể chậm hơn code chuyên biệt | có thể tối ưu riêng cho bài |

Bằng chứng từ project: domain đã mở rộng từ 3 lên 11 hành động (thêm pin, dọn bàn, quầy bar) và thêm hai ràng buộc (rảnh tay, ô trống) mà **không sửa dòng nào** trong parser, grounding hay thuật toán tìm kiếm.

---

## 13. Chương trình demo (`web/`)

- **Máy chủ** `web/server.py` (FastAPI): đọc problem, gọi đúng mã dùng trong thực nghiệm (`eval.runner`), kiểm chứng kế hoạch, trả về chuỗi trạng thái.
- **Giao diện** `web/static/` (HTML, JS, SVG): vừa một màn hình. Trái: hành động hiện tại, bản đồ lưới tự phóng to, dòng thời gian tô màu theo nhóm hành động (bấm để nhảy bước). Phải: robot (pin, khay, rảnh tay hay đang dẫn khách), tiến độ mục tiêu, trạng thái bàn và món, danh sách kế hoạch.
- **Chạy:** `scripts\3_demo_nhahang.bat` → `http://localhost:8000`.
- Ý tưởng tham khảo **Planimation** (ICAPS 2019 demo): trực quan hoá kế hoạch PDDL giúp phát hiện lỗi mô hình mà đọc chuỗi hành động khó thấy.

---

## 14. Câu hỏi bảo vệ và gợi ý trả lời

1. **Đề tài giải bài toán gì?** → Tìm dãy hành động cho robot phục vụ xong mọi khách và trả nhà hàng về trạng thái sạch; lập kế hoạch cổ điển, không phải lập lịch.
2. **Vì sao chọn nhà hàng?** → Có tài liệu nghiên cứu (Mohseni-Kabir 2021, Colaco và Sridharan), có ràng buộc thứ tự và tài nguyên rõ ràng.
3. **Domain có mấy hành động, liệt kê?** → 11 hành động (bảng 3.3).
4. **Sao bếp và quầy bar là hai hành động?** → Hai nơi khác nhau, món mỗi loại chỉ lấy ở đúng nơi; khai báo tường minh bằng `do-an/do-uong`, `la-bep/la-quay-bar`.
5. **Grounding là gì?** → Phần 5.
6. **A\* tối ưu khi nào?** → Khi h chấp nhận được (phần 6.2).
7. **Heuristic của nhóm chấp nhận được không, vì sao?** → Phần 7.5, cộng bằng chứng độ dài trùng LM-cut.
8. **Vì sao LAMA nhanh hơn?** → Phần 9.4; so trong cùng nhóm thì A\* + h_riêng hơn LM-cut.
9. **Bài nào thất bại, vì sao?** → Phần 11, ba nhóm nguyên nhân có số liệu.
10. **Vì sao không viết Python giải trực tiếp?** → Phần 12.
11. **Kế hoạch có đúng không, kiểm tra thế nào?** → Bộ kiểm chứng độc lập trên domain gốc (phần 8); 28 test tự động (`python -m pytest -q`).
12. **Hai robot chia việc và chạy song song thế nào?** → Phần 3.6.
13. **Hướng phát triển?** → Đưa pin và khay vào heuristic; chi phí hành động khác nhau theo khoảng cách; lập kế hoạch thời gian (PDDL 2.1); tích hợp ROSPlan để chạy trên robot mô phỏng.

---

## 15. Tài liệu đọc thêm

| Chủ đề | Tài liệu | Đọc phần |
|---|---|---|
| Tổng quan lập kế hoạch, mô hình trạng thái, heuristic | H. Geffner, B. Bonet, *IJCAI-16 Tutorial on Planning* — https://bonetblai.github.io/reports/IJCAI16-Tutorial.pdf | slide 19–27 (mô hình, tìm kiếm, h_max/h_add) |
| Sách nền | M. Ghallab, D. Nau, P. Traverso, *Automated Planning: Theory and Practice*, 2004 | ch. 2 (STRIPS), ch. 4 (tìm kiếm) |
| PDDL thực hành | https://planning.wiki | Reference → PDDL |
| STRIPS | R. Fikes, N. Nilsson, 1971 | toàn bài |
| Độ phức tạp | T. Bylander, 1994 | kết quả PSPACE-đầy đủ |
| h_max, h_add | B. Bonet, H. Geffner, *Planning as heuristic search*, AIJ 2001 | mục 3 |
| h_FF | J. Hoffmann, B. Nebel, *The FF planning system*, JAIR 2001 | mục 4 |
| Fast Downward | M. Helmert, JAIR 2006 | mục 2–3 (translator, SAS+) |
| LAMA | S. Richter, M. Westphal, JAIR 2010 | landmark, preferred operators |
| LM-cut | M. Helmert, C. Domshlak, ICAPS 2009 | toàn bài |
| Môi trường lưới | Carroll và cộng sự, *Overcooked-AI*, NeurIPS 2019 | phần mô tả môi trường |
| Trực quan hoá | Planimation, ICAPS 2019 demo | toàn bài |
| Robot nhà hàng | Mohseni-Kabir và cộng sự, 2021 | phần mô hình hoá nhiệm vụ |
