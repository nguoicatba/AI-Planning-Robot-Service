# Đề 6 — Lập kế hoạch tự động bằng PDDL: Tài liệu học từ con số 0

Nov 24, 2026 · @kin

## Giới thiệu và cách dùng tài liệu

Đề 6 yêu cầu mô hình hóa một miền bằng PDDL, **tự cài** ít nhất một thuật toán tìm kiếm, so với Fast Downward/Metric-FF trên ≥ 10 bài toán, rồi phân tích lỗi và giải trình vì sao dùng PDDL. Tài liệu này dẫn bạn từ con số 0 tới mức giải thích được từng dòng code trong repo `btl` và trả lời được hội đồng.

**Yêu cầu của đề, đối chiếu với repo:**

| Yêu cầu | Trong repo `btl` | Phần học |
| --- | --- | --- |
| Domain ≥ 8 hành động có pre/effect | `domain/domain.pddl` (10 hành động) | Phần 2 |
| ≥ 10 problem tăng dần | `problems/p01..p15`, `u01` | Phần 2, 6 |
| Tự cài thuật toán tìm kiếm | `planner/search.py`, `planner/heuristics.py` | Phần 3, 4, 5 |
| So với Fast Downward / Metric-FF | `eval/runner.py` | Phần 6 |
| Phân tích lỗi, so sánh phương pháp | `eval/report.py`, README | Phần 8 |

## Lộ trình học từ đầu đến cuối: kiến thức và tài liệu đi kèm

Học theo đúng thứ tự 10 bước dưới đây, khoảng 35–45 giờ. Mỗi bước ghi rõ cần học gì, đọc tài liệu nào (chương hoặc link cụ thể, số \[n\] tra ở mục Tài liệu tham khảo), đọc kèm phần nào của tài liệu này, làm bài tập gì, và thế nào là đạt. Chưa đạt bước trước thì chưa sang bước sau.

| Bước | Kiến thức cần học | Tài liệu đi kèm | Thực hành | Đạt khi |
| --- | --- | --- | --- | --- |
| 0. Nền tảng (3 giờ) | Python cơ bản, đồ thị, hàng đợi, heap, `dict`/`set`, phép toán bit | Bắt buộc: \[1\] Ch. 3, mục 3.1–3.4 (bài toán tìm kiếm, BFS). Tham khảo: tài liệu Python về `heapq`, `collections.deque` | Viết BFS tìm đường trên lưới 5×5 có tường | Giải thích được open list, closed list, vì sao BFS tìm đường ngắn nhất |
| 1. Mô hình lập kế hoạch cổ điển (3 giờ) | Không gian trạng thái, STRIPS (pre/add/del), giả định thế giới đóng, độ khó PSPACE | Bắt buộc: \[1\] Ch. 11, mục 11.1; Phần 1 của tài liệu này. Nên đọc: \[2\] Ch. 2. Tham khảo: \[4\], \[16\] | Tự kiểm tra cuối Phần 1 (viết pre/add/del cho `pick-up`) | Viết tay được trạng thái trước/sau một hành động |
| 2. PDDL (5 giờ) | Domain/problem, types, predicates, action, tĩnh/động, mẹo mô hình hóa | Bắt buộc: \[15\] mục Guide và Reference → PDDL 1.2; Phần 2. Nên đọc: hướng dẫn "Writing Planning Domains and Problems in PDDL" ([link](https://users.cecs.anu.edu.au/~patrik/pddlman/writing.html)). Tham khảo: \[5\], \[14\] | Đọc hết `domain/domain.pddl`; giải p01 trên editor.planning.domains; thêm action `return-to-dock` | Tự viết được 1 action mới chạy đúng |
| 3. Grounding (3 giờ) | Thay biến bằng object, cắt tỉa bằng predicate tĩnh, relaxed reachability, trạng thái bitmask | Bắt buộc: Phần 3; code `planner/grounding.py`. Nên đọc: \[10\] phần về bộ translator | Chạy `plan.py` trên p01 và p10, so `n_facts`, `n_actions` | Giải thích được vì sao `connected` không nằm trong bitmask |
| 4. Thuật toán tìm kiếm (5 giờ) | BFS, A\*, Weighted A\*, GBFS; admissible, consistent; chứng minh A\* tối ưu | Bắt buộc: \[1\] Ch. 3, mục 3.5–3.6; Phần 4; code `planner/search.py`. Tham khảo: \[6\], \[7\] | Chạy BFS và A\* + h\_max trên p04, so số nút | Chứng minh lại được mục 4.3 không nhìn tài liệu |
| 5. Heuristic (8 giờ, quan trọng nhất) | Delete relaxation, h\_max, h\_add, h\_FF, heuristic miền, đánh đổi thông tin / chi phí | Bắt buộc: \[1\] Ch. 11, mục 11.3; Phần 5; \[8\] (h\_max, h\_add); \[9\] phần heuristic relaxed plan. Nên đọc: \[3\] Ch. 2. Tham khảo: \[11\], \[12\] | Tính tay h\_max, h\_add, h\_FF cho p01 (mục 5.4), rồi bài tự kiểm tra cuối Phần 5 | Giải thích được vì sao h\_add không admissible và vì sao h(p01) = 4 < 6 |
| 6. Planner thực tế và kiểm chứng (3 giờ) | Fast Downward (translate → search), LAMA, LM-cut, VAL | Bắt buộc: Phần 6; \[17\] trang hướng dẫn chạy. Nên đọc: \[10\] phần tổng quan, \[12\] phần tổng quan. Tham khảo: \[11\], \[13\] | Chạy Fast Downward bằng Docker trên p05 với `lama-first` và `astar(lmcut())` | Giải thích được khác biệt giữa hai cấu hình |
| 7. Đọc code và chạy thực nghiệm (5 giờ) | Luồng dữ liệu planner, runner có timeout, chỉ số đánh giá | Bắt buộc: Phần 7; README repo `btl` | `run_all.bat`, đọc `results/report/report.md` | Mở bất kỳ file nào trong `planner/` và giải thích được hàm chính |
| 8. Phân tích lỗi và viết báo cáo (5 giờ) | Ba nhóm nguyên nhân thất bại, so sánh PDDL với code Python, viết theo mẫu IEEE | Bắt buộc: Phần 8; mục Tài liệu tham khảo. Cần tìm thêm: 3–5 bài Q1/Q2 2023–2026 | Viết 3 đoạn phân tích lỗi theo mẫu mục 8.2 từ kết quả thật | Mỗi đoạn có đủ hiện tượng, nguyên nhân, bằng chứng, hướng sửa |
| 9. Ôn bảo vệ (3 giờ) | Toàn bộ | Phần 9 | Trả lời 12 câu, làm bài tập cuối | Trả lời được cả 12 câu không nhìn tài liệu |

**Cách đọc mức độ:** *bắt buộc* là phải đọc để làm được bài; *nên đọc* để hiểu sâu và trích dẫn trong báo cáo; *tham khảo* là bài gốc, chỉ cần biết nội dung chính để trích.

**Lịch gợi ý cho nhóm:** tuần 1 làm bước 0–4, tuần 2 bước 5–6, tuần 3 bước 7–9. Chia người theo bước nhưng ai cũng phải đạt bước 1, 2, 4, 5 vì hội đồng hỏi bất kỳ ai.

**Cách đọc:** mỗi phần có khái niệm, ví dụ trên chính domain của nhóm, và chỗ tương ứng trong code. Trích dẫn dạng \[n\] trỏ tới mục Tài liệu tham khảo cuối bài (chuẩn IEEE), dùng lại được khi viết báo cáo. Sách nền nên có trong tay: \[1\] cho tìm kiếm và lập kế hoạch cơ bản, \[3\] cho heuristic.

## Phần 1. Lập kế hoạch tự động là gì

Lập kế hoạch cổ điển là tìm một **chuỗi hành động** đưa thế giới từ trạng thái đầu tới trạng thái thỏa mục tiêu \[1, Ch. 11\], \[2, Ch. 2\]. "Cổ điển" nghĩa là thế giới quan sát được đầy đủ, tất định, rời rạc, hữu hạn, và chỉ một tác nhân thay đổi nó \[2\].

### 1.1 Mô hình không gian trạng thái

Một bài toán lập kế hoạch là bộ năm \[3, Ch. 2\]:

```latex
\Pi = \langle S,\ s_0,\ S_G,\ A,\ f \rangle,\qquad f(a,s) = s' \ \text{nếu } a \in A(s)
```

- `S`: tập trạng thái; `s0`: trạng thái đầu; `S_G`: các trạng thái đích.
- `A(s)`: các hành động áp dụng được ở `s`; `f`: hàm chuyển trạng thái.
- **Kế hoạch** = dãy `a1, …, an` đi từ `s0` tới một trạng thái trong `S_G`. **Tối ưu** = tổng chi phí nhỏ nhất; với chi phí đơn vị, tối ưu = ngắn nhất.

Như vậy lập kế hoạch chính là **tìm đường trong đồ thị có hướng**: nút là trạng thái, cạnh là hành động. Khác bài toán tìm đường trên bản đồ ở chỗ đồ thị này **không được cho sẵn**: nó quá lớn để liệt kê, nên planner sinh nút dần trong lúc tìm.

### 1.2 STRIPS: mô tả gọn của không gian trạng thái

STRIPS \[4\] mô tả trạng thái bằng **tập các mệnh đề (atom) đang đúng**, và mỗi hành động `a` bằng ba tập: điều kiện `pre(a)`, tập thêm `add(a)`, tập xóa `del(a)`:

```latex
a \in A(s) \iff \mathit{pre}(a) \subseteq s, \qquad f(a,s) = \big(s \setminus \mathit{del}(a)\big) \cup \mathit{add}(a)
```

Ví dụ trong miền của nhóm, robot `r0` ở phòng `f1r0`, pin mức `b6`, đi sang `f1r1`:

- `pre` = {`at r0 f1r0`, `connected f1r0 f1r1`, `open f1r0 f1r1`, `battery r0 b6`, `next b5 b6`}
- `del` = {`at r0 f1r0`, `battery r0 b6`}; `add` = {`at r0 f1r1`, `battery r0 b5`}

**Giả định thế giới đóng:** atom không có trong `s` thì sai. Vì vậy trạng thái chỉ cần lưu các atom đúng.

### 1.3 Vì sao bài toán khó

Với `n` atom, số trạng thái có thể tới `2^n`. Bylander chứng minh quyết định có tồn tại kế hoạch STRIPS mệnh đề hay không là **PSPACE-đầy đủ** \[16\]. Vì thế không có thuật toán nhanh cho mọi bài; cách thực tế là **tìm kiếm có heuristic** \[8\], \[9\], nội dung Phần 4–5.

Ước lượng trên bài p10 của nhóm: 18 phòng × 12 mức pin cho mỗi robot, nhân với trạng thái 5 cửa (mở/đóng/khóa), vị trí 4 món đồ (ở phòng nào, đang được cầm, đã giao) và 3 phòng bẩn/sạch. Tích này lên tới hàng tỷ tổ hợp, dù phần lớn không đạt tới được. Đây là lý do BFS hết giờ từ khoảng p06–p08.

**Tự kiểm tra:** viết `pre`, `add`, `del` cho hành động `pick-up r0 i0 f1r2`. Trạng thái sau đó khác trước ở những atom nào?

## Phần 2. PDDL từ cơ bản tới domain của nhóm

PDDL là ngôn ngữ chuẩn để viết bài toán STRIPS (và mở rộng) dưới dạng độc lập với planner. Nó do McDermott và cộng sự đưa ra năm 1998 cho cuộc thi lập kế hoạch quốc tế (IPC) \[5\]; PDDL 2.1 thêm số học và thời gian \[14\]. Tra cứu cú pháp nhanh ở planning.wiki \[15\].

### 2.1 Hai file: domain và problem

| File | Chứa | Trong repo |
| --- | --- | --- |
| Domain | `:types`, `:predicates`, các `:action` (lược đồ có biến `?x`) | `domain/domain.pddl` |
| Problem | `:objects`, `:init` (trạng thái đầu), `:goal` | `problems/p01.pddl` … |

Một domain dùng cho nhiều problem: đây là ý "tách tri thức miền khỏi dữ liệu bài toán".

### 2.2 Đọc một action

```lisp
(:action move
  :parameters (?r - robot ?from ?to - room ?bh ?bl - level)
  :precondition (and (at ?r ?from) (connected ?from ?to) (open ?from ?to)
                     (battery ?r ?bh) (next ?bl ?bh))
  :effect (and (not (at ?r ?from)) (at ?r ?to)
               (not (battery ?r ?bh)) (battery ?r ?bl)))
```

- `:parameters` khai báo biến có kiểu (`:typing`).
- `:precondition` là hội (`and`) các atom phải đúng = `pre(a)`.
- `:effect`: atom có `not` là `del(a)`, còn lại là `add(a)`.

### 2.3 Domain hospital-robot: 10 hành động

| Hành động | Điều kiện chính | Kết quả |
| --- | --- | --- |
| `move` | ở phòng kề, lối đi mở, còn pin | sang phòng mới, pin − 1 |
| `open-door` | cửa đóng (không khóa) | mở cả 2 chiều |
| `unlock-door` | cửa khóa, có đúng thẻ | mở cả 2 chiều |
| `pick-key` | thẻ ở cùng phòng | có thẻ (không chiếm tay) |
| `pick-up` | tay rảnh, đồ ở cùng phòng | đang cầm đồ |
| `put-down` | đang cầm đồ | để đồ xuống, tay rảnh |
| `deliver` | đang cầm, ở phòng đích, phòng sạch | đã giao |
| `charge` | ở trạm sạc | pin + 1 |
| `ride-elevator` | ở sảnh thang máy | sang tầng khác, không tốn pin |
| `sanitize` | phòng bẩn, còn pin | phòng sạch, pin − 1 |

### 2.4 Predicate tĩnh và động

- **Tĩnh:** không xuất hiện trong effect nào, nên không bao giờ đổi: `connected`, `elevator`, `destination`, `charger`, `next`, `key-opens`.
- **Động (fluent):** `at`, `battery`, `open`, `closed`, `locked`, `holding`, `item-at`, `delivered`, `dirty`, `clean`…

Phân biệt hai loại này là nền tảng của grounding hiệu quả (Phần 3).

### 2.5 Mẹo mô hình hóa (giải thích được khi bảo vệ)

1. **Rời rạc hóa số học:** STRIPS không có số, nên pin là các mức `b0..bN` nối bởi `next`. PDDL 2.1 có numeric fluents \[14\], nhưng planner cổ điển và code tự cài của nhóm không hỗ trợ.
2. **Không dùng tiền điều kiện phủ định:** thay `(not (locked ?x ?y))` bằng predicate dương `open`/`closed`. Giữ được STRIPS thuần và đơn giản hóa heuristic relaxed.
3. **Hiệu ứng hai chiều:** mở cửa phải thêm cả `open x y` và `open y x`. Quên một chiều là lỗi mô hình kinh điển: robot đi được mà không về được.
4. **Nhúng quy tắc nghiệp vụ vào điều kiện:** `deliver` đòi `clean ?x` — buộc planner chèn `sanitize` trước khi giao.

### 2.6 Problem và bộ sinh bài toán

`generator/gen_problem.py` sinh p01 (3 phòng, 1 món) tới p15 (32 phòng, 4 tầng, 8 món, 2 robot). Dung lượng pin được tự nâng lên ≥ `2·(số phòng mỗi tầng − 1) + 1` để luôn đi được tới phòng xa nhất rồi quay về sạc. Bài `u01` cố ý để pin = 2, nên **vô nghiệm**, dùng cho phân tích lỗi.

**Thực hành:** mở `problems/p01.pddl` trên editor.planning.domains \[15\], bấm Solve, so kế hoạch 6 bước với planner của nhóm. Sau đó thử thêm action `return-to-dock` rồi viết goal "robot về phòng `f1r0`".

## Phần 3. Grounding và biểu diễn trạng thái

Grounding biến mỗi action schema có biến thành các hành động cụ thể bằng cách thay biến bằng object, ví dụ `move ?r ?from ?to ?bh ?bl` thành `move r0 f1r0 f1r1 b6 b5`. Mọi planner hiện đại đều ground trước khi tìm; Fast Downward gọi bước này là *translate* \[10\].

### 3.1 Bùng nổ tổ hợp

Số hành động cụ thể của một schema bằng tích kích thước miền các tham số:

```latex
|\text{ground}(\texttt{move})| = |R| \cdot |Rooms|^2 \cdot |Levels|^2
```

Với p15 (2 robot, 32 phòng, 16 mức pin) là 2 × 32² × 16² ≈ 524 nghìn biến thể, nhưng chỉ vài trăm có nghĩa (phòng phải kề nhau, mức pin phải liền nhau).

### 3.2 Hai kỹ thuật cắt tỉa (trong `planner/grounding.py`)

1. **Lọc sớm bằng predicate tĩnh:** gán tham số bằng quay lui; ngay khi một atom tĩnh như `connected ?from ?to` đủ biến, kiểm tra nó có trong `:init` không, sai thì cắt cả nhánh. Atom tĩnh sau đó bị bỏ khỏi trạng thái vì luôn đúng.
2. **Khả năng đạt tới trong bài toán relaxed:** bỏ hết delete, lặp đến điểm bất động để tìm mọi atom có thể đúng. Hành động có điều kiện không bao giờ đạt được bị loại. Đây cũng là ý tưởng của heuristic ở Phần 5 \[8\].

### 3.3 Trạng thái bằng bitmask

Mỗi atom động được đánh số 0..n−1; trạng thái là một số nguyên n bit, bit `i` = 1 nếu atom `i` đúng. Hai phép toán STRIPS thành phép bit:

```python
applicable = (state & a.pre) == a.pre
successor  = (state & ~a.delete) | a.add
```

Ưu điểm: so sánh và băm trạng thái rất nhanh (dùng thẳng làm khóa `dict`), tốn ít bộ nhớ.

### 3.4 Sinh trạng thái con nhanh

Duyệt mọi hành động ở mỗi nút tốn O(|A|). Code gắn mỗi hành động với một điều kiện *hiếm gặp nhất* của nó (thường là `at robot phòng`), rồi chỉ xét các hành động gắn với atom đang đúng. Fast Downward dùng cấu trúc cùng mục đích, gọi là *successor generator* \[10\].

**Tự kiểm tra:** vì sao `connected` không cần nằm trong bitmask trạng thái, còn `open` thì cần?

## Phần 4. Thuật toán tìm kiếm

Cả bốn thuật toán trong `planner/search.py` là biến thể của cùng một khung **tìm kiếm trên đồ thị**: lấy một nút từ danh sách mở (open), sinh nút con, bỏ nút đã gặp (closed) \[1, Ch. 3\]. Chúng chỉ khác ở **thứ tự lấy nút ra khỏi open**.

### 4.1 Ba khái niệm dùng xuyên suốt

- `g(n)`: chi phí đã đi từ gốc tới `n`. `h(n)`: ước lượng chi phí còn lại tới đích. `h*(n)`: chi phí còn lại thật (tối ưu).
- **Admissible:** `h(n) ≤ h*(n)` với mọi `n` (không bao giờ ước lượng quá).
- **Consistent:** `h(n) ≤ c(n, n') + h(n')` với mọi nút con `n'`. Consistent kéo theo admissible \[1, Ch. 3\].

### 4.2 So sánh bốn thuật toán

| Thuật toán | Thứ tự lấy nút | Đầy đủ | Tối ưu | Ghi chú |
| --- | --- | --- | --- | --- |
| BFS | nút nông nhất trước (hàng đợi FIFO) | Có | Có, khi chi phí đơn vị | Bộ nhớ O(b^d) |
| A\* \[6\] | nhỏ nhất `f = g + h` | Có | Có, khi `h` admissible | Cần mở lại nút nếu `h` không consistent |
| Weighted A\* \[7\] | nhỏ nhất `f = g + w·h`, `w > 1` | Có | Không; chi phí ≤ `w ×` tối ưu nếu `h` admissible | Đánh đổi chất lượng lấy tốc độ |
| Greedy Best-First | nhỏ nhất `h` | Có (trên đồ thị hữu hạn có closed list) | Không | Thường nhanh nhất, kế hoạch dài |

(`b` = số nhánh trung bình, `d` = độ sâu lời giải.)

### 4.3 Vì sao A\* với h admissible cho lời giải tối ưu (phác thảo chứng minh)

Gọi `C*` là chi phí tối ưu. Giả sử A\* lấy ra một đích `G2` có `g(G2) > C*`. Trên đường tối ưu luôn còn một nút `n` trong open với:

```latex
f(n) = g(n) + h(n) \le g(n) + h^*(n) = C^* < g(G_2) = f(G_2)
```

nên A\* phải lấy `n` trước `G2`, mâu thuẫn \[6\], \[1, Ch. 3\]. Code nhóm **mở lại** nút đã đóng khi tìm được đường ngắn hơn, nên vẫn tối ưu khi `h` admissible mà không consistent.

### 4.4 Chi tiết cài đặt trong repo

- BFS kiểm tra đích **khi sinh** nút (không chờ lấy ra): vẫn tối ưu với chi phí đơn vị và tiết kiệm một tầng.
- A\* / GBFS dùng `heapq`, khóa `(f, h, counter)`: hòa `f` thì ưu tiên `h` nhỏ (gần đích), `counter` giữ thứ tự ổn định.
- Nút có `h = ∞` (bài toán relaxed không đạt đích) bị cắt: nếu relaxed còn không tới được thì bài thật chắc chắn không tới được.
- Giới hạn thời gian và số nút trả về trạng thái `timeout` / `node_limit`.

### 4.5 Chứng minh vô nghiệm

BFS trả `unsolvable` khi open rỗng: mọi trạng thái đạt tới được đều đã xét mà không có đích. Với `u01`, BFS dừng sau 53 nút — đây là một **chứng minh** (vét cạn), không phải phỏng đoán.

**Tự kiểm tra:** với `w = 2`, Weighted A\* trên p06 cho kế hoạch 42 bước, bằng độ dài BFS tìm được. Điều đó có mâu thuẫn với cận `w ×` tối ưu không?

## Phần 5. Heuristic

Heuristic độc lập miền được tính tự động từ mô hình PDDL bằng cách giải một **bài toán nới lỏng (relaxed)** dễ hơn bài thật \[8\], \[3, Ch. 2\]. Đây là phần quyết định planner nhanh hay chậm, và là phần hội đồng hay hỏi nhất.

### 5.1 Delete relaxation

Bỏ hết tập xóa: atom một khi đúng thì đúng mãi. Trong bài relaxed, robot "ở mọi phòng đã từng đi qua" và pin không bao giờ giảm. Chi phí tối ưu của bài relaxed, ký hiệu `h+`, là admissible, nhưng tính `h+` là NP-khó \[16\], nên người ta xấp xỉ nó.

### 5.2 h\_max và h\_add (Bonet & Geffner \[8\])

Gán chi phí cho từng atom `p`, bắt đầu từ trạng thái `s`:

```latex
c(p) = \begin{cases} 0 & p \in s \\ \min_{a:\,p\in add(a)} \big[\, \mathrm{cost}(a) + \mathrm{agg}_{q \in pre(a)}\, c(q) \,\big] & \text{ngược lại} \end{cases}
```

- `h_max`: `agg` = max. **Admissible** (mỗi điều kiện ít nhất tốn chi phí của cái đắt nhất), nhưng rất yếu.
- `h_add`: `agg` = tổng. **Không admissible**, vì giả định các atom độc lập nên đếm trùng bước dùng chung; bù lại dẫn đường tốt hơn nhiều.
- Code tính bằng Dijkstra tổng quát: mỗi hành động có bộ đếm điều kiện chưa thỏa; về 0 thì "bắn" ra các atom nó thêm (`RelaxedHeuristic` trong `planner/heuristics.py`).

### 5.3 h\_FF (Hoffmann & Nebel \[9\])

Trích một **kế hoạch relaxed cụ thể** rồi đếm số hành động của nó. Khác HSP, FF không giả định các fact độc lập, nên một hành động dùng chung chỉ được đếm một lần \[9\]. Bài gốc trích bằng Graphplan trên bài relaxed \[9\]; code nhóm dùng biến thể phổ biến: lần ngược theo *best supporter* của h\_add. h\_FF không admissible.

### 5.4 Tính tay trên p01

p01: robot `r0` ở `f1r0`, pin `b6`; món `i0` ở `f1r2`, cần giao về `f1r0`; mọi cửa mở, mọi phòng sạch. Kế hoạch tối ưu dài **6** (sang, sang, nhặt, về, về, giao).

| Atom | c (h\_max) | c (h\_add) | Vì sao |
| --- | --- | --- | --- |
| `at r0 f1r0`, `battery r0 b6`, `item-at i0 f1r2`, `hand-free r0` | 0 | 0 | có sẵn trong `s0` |
| `at r0 f1r1` | 1 | 1 | `move` từ `f1r0`, điều kiện đều = 0 |
| `at r0 f1r2` | 2 | 2 | `move` từ `f1r1` (pin `b6` vẫn "đúng" trong relaxed) |
| `holding r0 i0` | 3 | 3 | `pick-up`, cần `at r0 f1r2` = 2 |
| `delivered i0` | 4 | 4 | `deliver` ở `f1r0`: `at r0 f1r0` = 0, `holding` = 3 |

Kết quả: h\_max = h\_add = 4; h\_FF = 4 (kế hoạch relaxed: move, move, pick-up, deliver). Cả ba đều **thấp hơn 6**, vì trong bài relaxed robot không cần quay về: `at r0 f1r0` không bao giờ bị xóa. Đây là ví dụ ngắn nhất giải thích vì sao delete relaxation ước lượng thấp.

### 5.5 Heuristic riêng miền (`HospitalHeuristic`)

Với mỗi món chưa giao: quãng đường BFS trên đồ thị phòng (robot → món → đích), cộng 2 hành động nhặt/giao, cộng số phòng đích còn bẩn (mỗi phòng tính 1 lần); lấy max quãng đường + tổng hành động cố định. Tính rất rẻ, nhưng **bỏ qua pin và cửa khóa**, nên khi dùng với GBFS dễ dẫn robot vào ngõ cụt hết pin. Dù vậy nó admissible: ba nhóm hành động (nhặt/giao, khử khuẩn, di chuyển) rời nhau và mỗi nhóm là cận dưới, còn bỏ qua pin và cửa chỉ làm ước lượng nhỏ đi. Vì vậy A\* + heuristic này cho kế hoạch tối ưu: p06 ra 42 bước trong 6,8 s (BFS mất 12,7 s), p04 chỉ mở 155 nút so với 712 của A\* + h\_max; test tests/test\_planner.py kiểm chứng độ dài trùng BFS ở p01–p05.

### 5.6 Đánh đổi: thông tin vs chi phí mỗi nút

Heuristic mạnh hơn thì mở ít nút hơn, nhưng mỗi nút tốn hơn. Thực nghiệm chạy thử của nhóm (timeout 20 s) cho thấy điều này rõ:

| Bài | Cấu hình | Nút mở rộng | Kết quả |
| --- | --- | --- | --- |
| p06 | BFS | 643 931 | giải được, 12,7 s, 42 bước |
| p06 | A\* + h\_max | > 123 000 | hết 20 s |
| p07 | BFS | 483 956 | 25 bước, 13,0 s |
| p07 | A\* + h\_FF | 214 | 25 bước, 0,09 s |
| p05 | GBFS + h\_FF | 80 | 30 bước (tối ưu là 16) |

Ở p07, A\* + h\_max mở ít nút hơn BFS khoảng 10 lần (48 353 so với 483 956) nhưng mỗi nút tốn hơn khoảng 11 lần, nên tổng thời gian vẫn chậm hơn (14,9 s so với 13,0 s); ở p06 nó hết giờ còn BFS giải được. Ngược lại, h\_FF giảm số nút ở p07 hơn 2000 lần nên thắng áp đảo.

### 5.7 Các heuristic mạnh hơn (nêu trong phần so sánh)

- **LM-cut** \[11\]: admissible và mạnh, Fast Downward dùng cho tìm kiếm tối ưu (`astar(lmcut())`).
- **Landmark** \[12\]: atom bắt buộc phải đúng ở một lúc nào đó trong mọi kế hoạch; planner LAMA kết hợp landmark với h\_FF (`lama-first`).
- **Causal graph heuristic** \[10\]: heuristic gốc của Fast Downward, dựa trên biểu diễn biến đa trị.

**Tự kiểm tra:** tính h\_add tại `s0` cho p01 nếu phòng `f1r0` bẩn. H\_max thay đổi thế nào?

## Phần 6. Fast Downward, VAL và thiết kế thực nghiệm

Baseline là Fast Downward \[10\] với hai cấu hình: `lama-first` (nhanh, không tối ưu) \[12\] và `astar(lmcut())` (tối ưu) \[11\]. Mọi kế hoạch được kiểm bằng VAL \[13\], một công cụ độc lập với planner.

### 6.1 Fast Downward hoạt động thế nào

Fast Downward không tìm trực tiếp trên biểu diễn mệnh đề của PDDL. Nó chạy ba pha \[10\]:

1. **Translate:** chuyển PDDL sang bài toán biến đa trị (SAS+). Ví dụ 15 atom `at r0 f1rX` gộp thành một biến `vị-trí(r0)` có 15 giá trị, làm lộ ràng buộc "robot chỉ ở một chỗ".
2. **Preprocess / knowledge compilation:** dựng cấu trúc dữ liệu tìm kiếm (successor generator…).
3. **Search:** tìm kiếm heuristic với cấu hình chọn qua `--search` hoặc `--alias`.

Cách chạy (Docker, dễ nhất trên Windows):

```bash
docker run --rm -v %cd%:/work aibasel/downward --alias lama-first /work/domain/domain.pddl /work/problems/p05.pddl
docker run --rm -v %cd%:/work aibasel/downward /work/domain/domain.pddl /work/problems/p05.pddl --search "astar(lmcut())"
```

### 6.2 VAL

VAL mô phỏng kế hoạch trên domain/problem và báo bước nào vi phạm điều kiện \[13\]: `Validate -v domain.pddl p05.pddl plan.txt`. Không có VAL, runner dùng `planner/validate.py`. Validator này mô phỏng trên tập atom, không dùng chung code grounding/bitmask với planner, nên bắt được lỗi grounding.

### 6.3 Chỉ số đánh giá

| Chỉ số | Ý nghĩa | Cách đo |
| --- | --- | --- |
| Coverage | % bài giải được, kế hoạch hợp lệ | đếm `solved` và `valid` |
| Thời gian | tách grounding và search | `ground_time`, `search_time` |
| Số nút mở rộng | thước đo độc lập phần cứng | `expanded` |
| Độ dài kế hoạch | chất lượng lời giải | `plan_length` |
| Chất lượng | độ dài tốt nhất / độ dài planner (1,0 = tốt nhất) | `report.py` |

Kiểu đánh giá này theo cách các cuộc thi IPC chấm planner: coverage với giới hạn thời gian/bộ nhớ, cộng điểm chất lượng so với lời giải tốt nhất \[12\].

### 6.4 Thực nghiệm công bằng

- Cùng máy, cùng timeout (mặc định 300 s), lặp 3 lần lấy trung bình; ghi CPU/RAM vào báo cáo.
- Planner Python chậm hơn C++ vài bậc, nên khi so với Fast Downward hãy so **số nút mở rộng** và **độ dài kế hoạch**, không chỉ thời gian.
- Luôn có `astar(lmcut())` làm chuẩn độ dài tối ưu khi nó giải được.

## Pipeline hệ thống từ đầu đến cuối

Toàn bộ hệ đề 6 chạy qua 9 giai đoạn, từ sinh bài toán tới báo cáo; `run_all.bat` chạy tuần tự cả 9. Bảng dưới ghi đầu vào, lệnh, đầu ra và cách kiểm tra từng giai đoạn.

| # | Giai đoạn | Đầu vào | Script / lệnh | Đầu ra | Kiểm tra đúng |
| --- | --- | --- | --- | --- | --- |
| 1 | Sinh bài toán | tham số preset (số tầng, phòng, món, cửa, robot, pin) | `python generator\gen_problem.py --preset all --out problems` | `problems/p01..p15.pddl`, `u01.pddl`, `problems_meta.json` | p01–p15 có nghiệm, u01 vô nghiệm |
| 2 | Đọc PDDL | `domain.pddl` + 1 problem | `planner/pddl_parser.py` (`parse_domain`, `parse_problem`) | đối tượng `Domain`, `Problem` | báo lỗi khi thiếu/thừa ngoặc |
| 3 | Grounding | `Domain`, `Problem` | `planner/grounding.py` (`ground`) | `Task`: facts, hành động cụ thể, bitmask init/goal | `n_facts`, `n_actions` in ra hợp lý |
| 4 | Tìm kiếm + heuristic | `Task`, thuật toán, heuristic | `python -m planner.plan domain\domain.pddl problems\p05.pddl --search astar --h hff` | kế hoạch, số nút, thời gian | BFS và A\* + h\_max cùng độ dài |
| 5 | Kiểm tra kế hoạch | kế hoạch | `planner/validate.py` hoặc VAL (`VAL_PATH`) | hợp lệ / bước vi phạm | mọi kế hoạch `valid = True` |
| 6 | Baseline | domain + problem | Fast Downward qua Docker (`set FD_MODE=docker`) | kế hoạch `lama-first`, `astar(lmcut())` | lời giải LM-cut là chuẩn độ dài tối ưu |
| 7 | Chạy thực nghiệm | mọi planner × mọi bài | `python eval\runner.py --timeout 300 --reps 3` | `results/results.csv` | không có dòng `error` |
| 8 | Báo cáo | `results.csv` | `python eval\report.py` | `results/report/report.md`, `time.png`, `expanded.png`, `coverage.png` | coverage, thời gian, số nút, độ dài đủ bảng |
| 9 | Kiểm thử | toàn bộ code | `python -m pytest -q` | 16 test | 16 passed |

**Cài đặt một lần trước khi chạy:** `setup_venv.bat` (tạo `.venv`, cài thư viện, chạy test). Fast Downward và VAL là tuỳ chọn; thiếu chúng thì giai đoạn 5 dùng validator tự viết và giai đoạn 6 bị bỏ qua.

**Luồng dữ liệu bên trong một lần giải (giai đoạn 2–5):** xem sơ đồ ở Phần 7.

## Phần 7. Đọc code repo `btl`

Nên đọc code theo đúng thứ tự dữ liệu chảy qua planner: PDDL → parser → grounding → tìm kiếm + heuristic → kế hoạch → kiểm tra → báo cáo.

```text
PDDL đầu vào ──► Parser ──► Grounding ──► Tìm kiếm ──► Kiểm tra plan ──► Báo cáo
(domain.pddl,    (pddl_     (grounding.py:  (search.py)   (validate.py    (runner.py,
 p01..p15)        parser.py)  atom → bit,       ▲  │         / VAL)          report.py)
                              action → mask)    │  ▼
                                            Heuristic (heuristics.py): h(s) mỗi nút
```

Grounding chạy một lần; tìm kiếm gọi heuristic tại mỗi nút sinh ra, nên chi phí heuristic nhân lên theo số nút (mục 5.6).

| Thứ tự | File | Đọc để hiểu | Hàm chính |
| --- | --- | --- | --- |
| 1 | `domain/domain.pddl` | 10 hành động (Phần 2) | — |
| 2 | `generator/gen_problem.py` | cách sinh bài, bảo đảm có nghiệm, bài `u01` | `generate`, `PRESETS` |
| 3 | `planner/pddl_parser.py` | tách token, dựng cây S-expression, đọc kiểu | `parse_domain`, `parse_problem` |
| 4 | `planner/grounding.py` | Phần 3: cắt tỉa tĩnh, reachability, bitmask | `ground`, `Task.applicable`, `Task.apply` |
| 5 | `planner/search.py` | Phần 4 | `bfs`, `best_first` |
| 6 | `planner/heuristics.py` | Phần 5 | `RelaxedHeuristic`, `HospitalHeuristic` |
| 7 | `planner/validate.py` | kiểm tra kế hoạch độc lập | `validate_plan` |
| 8 | `planner/plan.py` | CLI gộp tất cả | `solve` |
| 9 | `eval/runner.py` | chạy mọi planner × bài, timeout cứng bằng process riêng, gọi Fast Downward/VAL | `run_own`, `run_fd` |
| 10 | `eval/report.py` | bảng coverage, thời gian, số nút, biểu đồ | `main` |
| 11 | `tests/test_planner.py` | các tính chất được kiểm chứng | 16 test |

### 7.1 Lệnh thực hành theo từng bước

```bat
python -m planner.plan domain\domain.pddl problems\p01.pddl --search bfs
python -m planner.plan domain\domain.pddl problems\p04.pddl --search astar --h hmax
python -m planner.plan domain\domain.pddl problems\p04.pddl --search astar --h hff
python -m planner.plan domain\domain.pddl problems\p10.pddl --search gbfs --h domain -o plan.txt
python -m pytest -q
```

So `expanded` và `plan_length` giữa các lệnh trên cùng một bài: đó chính là nội dung Phần 4–5 hiện ra thành số.

### 7.2 Test nói gì về tính đúng

- BFS và A\* + h\_max cùng tối ưu, nên phải cho **cùng độ dài** trên p04.
- A\* + heuristic riêng miền cho cùng độ dài với BFS ở p01–p05; h\_max và h\_domain tại trạng thái đầu ≤ độ dài tối ưu (kiểm tra admissible trên một điểm).
- `u01` phải được báo `unsolvable`; validator phải bác bỏ kế hoạch sai.

## Phần 8. Phân tích lỗi và so sánh phương pháp

Đề yêu cầu chỉ ra bài nào thất bại và vì sao: thiếu heuristic tốt, không gian trạng thái quá lớn, hay mô hình PDDL sai. Mỗi nguyên nhân có một dấu hiệu nhận biết riêng trong kết quả.

### 8.1 Ba nhóm nguyên nhân và dấu hiệu

| Nguyên nhân | Dấu hiệu trong `results.csv` | Ví dụ trong repo | Cách xử lý |
| --- | --- | --- | --- |
| Không gian trạng thái quá lớn | `timeout` với `expanded` rất lớn, BFS/A\* tối ưu chết trước | BFS từ p08, A\* + h\_max từ p06 | heuristic mạnh hơn, bỏ tối ưu (GBFS, Weighted A\*) |
| Heuristic bị "lừa" | giải được nhưng kế hoạch rất dài, hoặc `expanded` tăng vọt ở một bài nhỏ | GBFS + h\_domain p06: 76 bước so với 42 tối ưu, vì bỏ qua pin | thêm pin vào heuristic, dùng h\_FF |
| Mô hình PDDL sai | `unsolvable` trên bài đáng lẽ có nghiệm, hoặc VAL báo thiếu điều kiện | p03 ban đầu vô nghiệm vì pin 6 < 8 bước đi-về | sửa generator / domain, chạy lại VAL |

### 8.2 Cách viết một đoạn phân tích lỗi (mẫu)

> GBFS + h\_FF hết giờ ở p15 (32 phòng, 8 món), trong khi GBFS + h\_domain giải trong 3,2 s. Nguyên nhân là **chi phí mỗi nút**: h\_FF chạy Dijkstra relaxed trên toàn bộ hành động đã ground ở mỗi nút, còn h\_domain chỉ tra bảng khoảng cách tính sẵn. Bù lại, h\_domain bỏ qua pin nên kế hoạch dài hơn (p10: 111 so với 98 bước).

Mỗi đoạn cần đủ bốn ý: **hiện tượng** (số liệu), **nguyên nhân** (gắn với lý thuyết Phần 4–5), **bằng chứng** (số nút, thời gian/nút), **hướng sửa**.

### 8.3 Vì sao dùng PDDL thay vì viết code Python giải trực tiếp

| Tiêu chí | PDDL + planner | Code Python riêng cho miền |
| --- | --- | --- |
| Thay đổi miền | sửa domain, planner giữ nguyên | sửa cả thuật toán |
| Heuristic | sinh tự động từ mô hình (h\_add, h\_FF, LM-cut) \[8\], \[9\], \[11\] | phải tự thiết kế cho từng miền |
| Dùng lại | chạy được Fast Downward, LAMA và các planner IPC \[10\], \[12\] | không |
| Kiểm chứng | VAL kiểm tra độc lập \[13\] | phải tự viết test |
| Tốc độ trên một miền cố định | chậm hơn (grounding, tổng quát) | có thể nhanh hơn nhiều |
| Biểu diễn | khó với số học, thời gian (cần PDDL 2.1 \[14\]) | tùy ý |

Kết luận nên viết: PDDL đáng giá khi miền hay thay đổi hoặc cần so nhiều planner; code riêng chỉ thắng khi miền cố định và cần tốc độ cực đại. Chính nhóm đã thấy điều này: heuristic riêng miền nhanh nhất nhưng phải viết tay và cho kế hoạch kém hơn.

## Phần 9. Câu hỏi bảo vệ và gợi ý trả lời

Trả lời được 12 câu dưới đây mà không nhìn tài liệu là đã làm chủ đề 6. Mỗi gợi ý chỉ là ý chính; khi trả lời hãy kèm số liệu từ kết quả của nhóm.

1. **Lập kế hoạch cổ điển khác tìm đường trên bản đồ ở đâu?** Gợi ý: đồ thị không cho sẵn, sinh dần từ mô hình STRIPS; kích thước tới 2^n; tồn tại kế hoạch là PSPACE-đầy đủ \[16\].
2. **Vì sao pin lại là `b0..bN` mà không phải một con số?** Gợi ý: STRIPS không có số học; PDDL 2.1 có numeric fluents \[14\] nhưng planner cổ điển và code tự cài không hỗ trợ; cái giá là số hành động ground tăng theo bình phương số mức.
3. **Predicate tĩnh là gì, dùng để làm gì?** Gợi ý: không có trong effect nào; cắt tỉa sớm khi ground và bỏ khỏi trạng thái.
4. **Chứng minh A* với h admissible tối ưu.*\* Gợi ý: mục 4.3, nút `n` trên đường tối ưu có `f(n) ≤ C*` \[6\].
5. **h\_max admissible, h\_add thì không. Vì sao?** Gợi ý: max ≤ chi phí relaxed tối ưu ≤ chi phí thật; tổng thì đếm trùng hành động dùng chung \[8\].
6. **h\_FF khác h\_add ở đâu?** Gợi ý: đếm hành động trong một kế hoạch relaxed cụ thể, mỗi hành động một lần, không giả định fact độc lập \[9\].
7. **Tại sao h(p01) = 4 trong khi kế hoạch tối ưu dài 6?** Gợi ý: mục 5.4, relaxed không xóa `at r0 f1r0` nên không cần quay về.
8. **Vì sao BFS lại nhanh hơn A* + h\_max trên p06?*\* Gợi ý: mục 5.6, đánh đổi số nút và chi phí mỗi nút.
9. **Vì sao GBFS nhanh nhưng kế hoạch dài?** Gợi ý: chỉ nhìn h, bỏ qua g; heuristic không admissible còn kéo sai hướng (p05: 30 so với 16).
10. **Làm sao biết một bài vô nghiệm?** Gợi ý: BFS vét cạn (u01: 53 nút), hoặc heuristic relaxed = ∞ tại gốc.
11. **Fast Downward khác planner của nhóm những gì?** Gợi ý: biến đa trị SAS+, causal graph heuristic, preferred operators, C++ \[10\]; LAMA = landmark + h\_FF \[12\].
12. **Vì sao dùng PDDL mà không code Python riêng?** Gợi ý: bảng mục 8.3.

**Bài tập kiểm tra cuối cùng:** thêm action `use-elevator-with-card` (thang máy cần thẻ), sinh lại p05, chạy cả 4 cấu hình, và giải thích kết quả thay đổi ra sao bằng ngôn ngữ Phần 4–5.

## Tài liệu tham khảo

Trình bày theo chuẩn IEEE; có thể chép thẳng vào báo cáo. Các bài \[9\], \[10\] đã đối chiếu với trang JAIR/arXiv; các mục còn lại nên kiểm lại số trang bằng Google Scholar trước khi nộp.

1. S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed. Hoboken, NJ, USA: Pearson, 2020.
2. M. Ghallab, D. Nau, and P. Traverso, *Automated Planning: Theory and Practice*. San Francisco, CA, USA: Morgan Kaufmann, 2004.
3. H. Geffner and B. Bonet, *A Concise Introduction to Models and Methods for Automated Planning*. San Rafael, CA, USA: Morgan & Claypool, 2013.
4. R. E. Fikes and N. J. Nilsson, "STRIPS: A new approach to the application of theorem proving to problem solving," *Artificial Intelligence*, vol. 2, no. 3–4, pp. 189–208, 1971.
5. D. McDermott *et al.*, "PDDL — The Planning Domain Definition Language," Yale Center for Computational Vision and Control, Tech. Rep. CVC TR-98-003, 1998.
6. P. E. Hart, N. J. Nilsson, and B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," *IEEE Trans. Syst. Sci. Cybern.*, vol. 4, no. 2, pp. 100–107, 1968.
7. I. Pohl, "Heuristic search viewed as path finding in a graph," *Artificial Intelligence*, vol. 1, no. 3–4, pp. 193–204, 1970.
8. B. Bonet and H. Geffner, "Planning as heuristic search," *Artificial Intelligence*, vol. 129, no. 1–2, pp. 5–33, 2001.
9. J. Hoffmann and B. Nebel, "The FF planning system: Fast plan generation through heuristic search," *J. Artif. Intell. Res.*, vol. 14, pp. 253–302, 2001, doi: 10.1613/jair.855. [arXiv](https://arxiv.org/abs/1106.0675)
10. M. Helmert, "The Fast Downward planning system," *J. Artif. Intell. Res.*, vol. 26, pp. 191–246, 2006, doi: 10.1613/jair.1705. [arXiv](https://arxiv.org/abs/1109.6051)
11. M. Helmert and C. Domshlak, "Landmarks, critical paths and abstractions: What's the difference anyway?," in *Proc. 19th Int. Conf. Automated Planning and Scheduling (ICAPS)*, 2009, pp. 162–169.
12. S. Richter and M. Westphal, "The LAMA planner: Guiding cost-based anytime planning with landmarks," *J. Artif. Intell. Res.*, vol. 39, pp. 127–177, 2010.
13. R. Howey, D. Long, and M. Fox, "VAL: Automatic plan validation, continuous effects and mixed initiative planning using PDDL," in *Proc. 16th IEEE Int. Conf. Tools with Artificial Intelligence (ICTAI)*, 2004, pp. 294–301.
14. M. Fox and D. Long, "PDDL2.1: An extension to PDDL for expressing temporal planning domains," *J. Artif. Intell. Res.*, vol. 20, pp. 61–124, 2003.
15. Planning.Wiki contributors, "Planning.Wiki — The AI Planning & PDDL Wiki." \[Online\]. Available: <https://planning.wiki>
16. T. Bylander, "The computational complexity of propositional STRIPS planning," *Artificial Intelligence*, vol. 69, no. 1–2, pp. 165–204, 1994.
17. Fast Downward project, "Fast Downward documentation." \[Online\]. Available: <https://www.fast-downward.org>

**Còn thiếu cho literature review:** các bài trên là nền tảng kinh điển (1968–2013), không tính là "3 năm gần đây". Nhóm cần tìm thêm 3–5 bài Q1/Q2 từ 2023–2026 (từ khóa gợi ý: "LLM PDDL planning", "learned heuristics classical planning"; tạp chí: *Artificial Intelligence*, *JAIR*) và kiểm tra hạng Q trên Scimago.
