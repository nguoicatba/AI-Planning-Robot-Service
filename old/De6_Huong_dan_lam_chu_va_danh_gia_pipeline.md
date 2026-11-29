# Đề 6 — Hướng dẫn làm chủ bài toán và tự đánh giá pipeline

> Mục đích: sau khi làm hết tài liệu này, bạn **tự giải thích được** bài toán, **tự chạy và đọc được** từng khâu của
> hệ thống, và **tự kiểm tra được** pipeline (do Claude viết) có đúng hay không — không cần tin lời ai.
>
> Cách học: đọc một phần → **chạy lệnh** → so kết quả với "đáp án mong đợi". Lệnh chạy trong thư mục `btl`
> sau khi `.venv\Scripts\activate`. Mọi số liệu "mong đợi" dưới đây là số thật đã chạy.
>
> Thời lượng gợi ý: 4 buổi × 2 giờ (lộ trình ở cuối tài liệu).

---

## Phần 0 — Bức tranh một trang

**Bài toán:** cho mô tả thế giới (domain) + tình huống cụ thể (problem) bằng PDDL → máy **tự tìm chuỗi hành động**
đưa trạng thái đầu tới trạng thái đích. Không ai lập trình sẵn các bước.

```
domain.pddl + e09.pddl
   │  [1] Parser: đọc chữ → cấu trúc (Action có pre / add / del)
   ▼
   │  [2] Grounding: thay biến bằng đối tượng cụ thể → 172 hành động, 54 fact; trạng thái = 1 số nguyên (bitmask)
   ▼
   │  [3] Tìm kiếm: BFS / A* / WA* / GBFS duyệt đồ thị trạng thái  ◄── [4] Heuristic h(s): "còn khoảng bao nhiêu bước?"
   ▼
   │  [5] Kiểm chứng: mô phỏng lại kế hoạch, độc lập với [2]
   ▼
kế hoạch 6 bước + số nút mở rộng + thời gian      ──► [6] Thực nghiệm (runner) ──► [7] Báo cáo (report)
```

**Ba câu bạn phải nói được bằng lời của mình:**
1. *Vì sao cần heuristic?* — Không gian trạng thái tăng theo cấp số nhân; BFS ở bài e03 (1 rover, 4 điểm) đã phải mở 643 454 trạng thái.
2. *Vì sao A\* cho kế hoạch tối ưu?* — Nếu h không bao giờ ước lượng quá chi phí thật (admissible), A\* không thể lấy ra một đích tệ hơn trước khi xét hết đường tốt hơn.
3. *Vì sao PDDL?* — Tri thức (domain) tách khỏi thuật toán: cùng planner chạy được domain nhà hàng tự thiết kế, Rovers, Barman mà không sửa code tìm kiếm.

---

## Phần 0b — Đề tài này thuộc lĩnh vực gì?

### Vị trí trong bản đồ AI

```
Trí tuệ nhân tạo (AI)
├── Học máy (Machine Learning)           ← học từ dữ liệu
└── AI biểu trưng / dựa trên tri thức     ← suy luận từ tri thức được biểu diễn tường minh
    ├── Biểu diễn tri thức & suy diễn logic (luật, logic vị từ, ontology…)
    ├── Thoả mãn ràng buộc (CSP)
    └── LẬP KẾ HOẠCH TỰ ĐỘNG (Automated Planning)          ← ĐỀ 6 nằm ở đây
        ├── Lập kế hoạch cổ điển (Classical Planning)      ← tất định, quan sát đầy đủ, hành động tuần tự
        │   ├── Lập kế hoạch như TÌM KIẾM HEURISTIC          ← cách project giải (BFS, A*, GBFS + h_max, h_FF…)
        │   ├── Lập kế hoạch bằng SAT, symbolic search…     (cách khác, không dùng trong project)
        │   └── Ngôn ngữ biểu diễn: STRIPS → PDDL           ← cách project biểu diễn tri thức
        ├── Lập kế hoạch thời gian / số (PDDL 2.1, PDDL+)
        ├── Lập kế hoạch phân cấp (HTN)
        └── Lập kế hoạch bất định (MDP, POMDP)
```

**Trong môn "Các hệ cơ sở tri thức nâng cao":** một hệ cơ sở tri thức gồm **cơ sở tri thức** + **động cơ suy diễn**.
Ở đề 6:

| Thành phần của hệ CSTT | Trong project | File |
|---|---|---|
| Cơ sở tri thức (tri thức về hành động) | Domain PDDL: mỗi hành động là một "luật" *nếu tiền điều kiện thì thay đổi thế giới* | `domain\domain.pddl` |
| Sự kiện / dữ kiện (fact) | Trạng thái đầu + mục tiêu của từng bài | `problems\*.pddl` |
| Động cơ suy diễn | Tìm kiếm tiến trên không gian trạng thái + heuristic | `planner\` |
| Giải thích / kiểm chứng | Kế hoạch là chuỗi suy diễn có thể kiểm tra từng bước | `planner\validate.py` |

So với hệ luật suy diễn tiến (forward chaining) đã học: suy diễn tiến **cộng dồn** sự kiện và không bao giờ xoá;
lập kế hoạch thì hành động vừa **thêm** vừa **xoá** fact (rover rời chỗ cũ, camera mất hiệu chỉnh) và phải **chọn**
hành động nào làm trước → bùng nổ tổ hợp → cần thuật toán tìm kiếm và heuristic. Bỏ hết phần "xoá" đi thì lập kế hoạch
lại giống suy diễn tiến — đó chính là ý tưởng của heuristic nới lỏng xoá (h_max, h_add, h_FF).

### Đề 6 dùng kiến thức gì (bản đồ kiến thức)

| # | Kiến thức | Mức cần | Dùng ở đâu trong project |
|---|---|---|---|
| K1 | Bài toán tìm kiếm: trạng thái, hành động, đồ thị trạng thái | Nắm chắc | Toàn bộ `search.py` |
| K2 | BFS, UCS, Greedy, A\*, admissible, consistent | Nắm chắc + chứng minh được A\* tối ưu | `search.py`, mục "kế hoạch tối ưu" |
| K3 | Mô hình STRIPS (pre / add / del), giả định thế giới đóng | Nắm chắc | `grounding.py` (bitmask) |
| K4 | Ngôn ngữ PDDL: domain / problem, types, predicates, actions | Đọc + viết được domain nhỏ | `domain.pddl`, `pddl_parser.py` |
| K5 | Grounding, fact tĩnh / động | Hiểu nguyên lý | `grounding.py` |
| K6 | Nới lỏng xoá: h_max, h_add, h_FF | Hiểu và tính tay được trên ví dụ nhỏ | `heuristics.py` |
| K7 | Thiết kế heuristic riêng miền + chứng minh admissible | Tự giải thích được | `RoversHeuristic` |
| K8 | Độ phức tạp (PSPACE), vì sao bùng nổ trạng thái | Biết kết luận | Phần phân tích lỗi |
| K9 | Planner chuẩn: Fast Downward, LAMA, LM-cut; VAL | Biết dùng, biết so sánh công bằng | `runner.py`, baseline |
| K10 | Thiết kế thực nghiệm: coverage, số nút, độ dài, timeout | Biết đọc bảng, biết chỉ lỗi | `runner.py`, `report.py` |

### Tài liệu đọc và video theo từng khối kiến thức

| Khối | Đọc (ưu tiên từ trên xuống) | Xem video |
|---|---|---|
| **K1–K2: Tìm kiếm, A\*** | AIMA (Russell & Norvig, 4th ed.) **chương 3**; slide CS188 *Informed Search*: https://inst.eecs.berkeley.edu/~cs188/sp25/assets/lectures/cs188-sp25-lec03.pdf | **UC Berkeley CS188**, Lecture 2 *Uninformed Search* và Lecture 3 *Informed Search* (Dan Klein / Pieter Abbeel) — danh sách video: https://ai.berkeley.edu/lecture_videos.html |
| **K3–K4: Lập kế hoạch, STRIPS, PDDL** | AIMA **chương 11**; Planning.Wiki – *What is PDDL*: https://planning.wiki/guide/whatis/pddl ; slide PDDL ngắn của ĐH Basel: https://ai.dmi.unibas.ch/_files/teaching/hs22/po/misc/pddl_intro.pdf ; sách Haslum et al. (2019) *An Introduction to PDDL*, ch.1–3 | **ĐH Edinburgh – INF2D**: 16a *Why Planning*, 16b *Introduction to PDDL*, 16c *Examples in PDDL*: https://opencourse.inf.ed.ac.uk/archives/23-24/node/1794.html ; 17a *State-space search in planning*: https://opencourse.inf.ed.ac.uk/node/1795 |
| **Thực hành PDDL** | Lab PDDL của ICAPS 2020 Summer School (dùng editor online): https://icaps20subpages.icaps-conference.org/students/summer-school/icaps-online-summer-school-program/ | Video Lab PS-1 trong chính trang trên; tự gõ domain ở http://editor.planning.domains |
| **Tổng quan AI Planning (nghe cho có bức tranh)** | Ghi chú bài giảng *Introduction to AI Planning* (Aiello & Georgievski, ĐH Stuttgart): https://arxiv.org/abs/2412.11642 | **AI Planning MOOC – ĐH Edinburgh** (Austin Tate, Gerhard Wickler; có video phỏng vấn Jörg Hoffmann – tác giả FF): https://www.aiai.ed.ac.uk/project/plan/ooc/ ; **KCL – Introduction to AI Planning** (Amanda & Andrew Coles, 2 phần): https://nms.kcl.ac.uk/planning/resources.html |
| **K5–K7: Grounding, nới lỏng xoá, heuristic** | Slide khoá *Planning and Optimization* (ĐH Basel, Helmert & Röger) — phần **D1–D2 Delete Relaxation**, **C1–C2 Classical Planning Algorithms**: https://dmi.unibas.ch/en/studies/computer-science/course-offer-fall-semester-25/lecture-planning-and-optimization/ ; paper Bonet & Geffner 2001 (mục 1–4); Hoffmann & Nebel 2001 (mục 1–4) | Bài giảng ICAPS 2010 *Landmarks in Heuristic-Search Planning* (nâng cao, xem sau khi hiểu h_max/h_FF): https://videolectures.net/videos/icaps2010_sanner_lhsp |
| **K8: Độ phức tạp** | Slide Basel **B6–B7 Computational Complexity of Planning** (link trên); Bylander 1994 (chỉ đọc phần kết quả) | — |
| **K9: Fast Downward, LAMA, VAL** | Helmert 2006 (mục 1–3); Richter & Westphal 2010 (mục 1–2); trang VAL: https://nms.kcl.ac.uk/planning/software/val.html | — (học bằng cách chạy: Phần 3 mục 5–6) |
| **K10: Thực nghiệm** | Đọc `eval\runner.py`, `eval\report.py`; bài tổng kết IPC 2023 (Taitler et al., AI Magazine 2024) để xem cách cuộc thi đo | — |

> Danh sách paper đầy đủ, có DOI và cách trích dẫn: `De6_Kien_thuc_nen_va_Papers.md`.
> Nếu chỉ có rất ít thời gian: xem CS188 Lecture 3 (một buổi giảng) + video ngắn INF2D 16b + đọc AIMA ch.11 là đủ để bắt đầu Phần 1.

---

## Phần 1 — Hiểu bài toán Rovers bằng tay

### 1.1. Đọc domain (`domain\domain.pddl`)

Mở file, tìm từng `(:action ...)` và điền bảng sau **trước khi** xem đáp án:

| Hành động | Cần gì (precondition) | Làm thay đổi gì (effect) |
|---|---|---|
| navigate | ? | ? |
| sample_soil | ? | ? |
| drop | ? | ? |
| calibrate | ? | ? |
| take_image | ? | ? |
| communicate_image_data | ? | ? |

<details><summary>Đáp án</summary>

| Hành động | Precondition | Effect |
|---|---|---|
| navigate r y z | r ở y; `can_traverse r y z`; `visible y z` | r rời y, tới z |
| sample_soil r s p | r ở p; p còn mẫu đất; r có bộ phân tích đất; kho s của r trống | r có dữ liệu đất @p; kho đầy; mẫu biến mất khỏi p |
| drop r s | kho s của r đầy | kho trống (**dữ liệu vẫn còn**) |
| calibrate r i t w | r có camera i; r ở w; w nhìn thấy mục tiêu hiệu chỉnh t của i | camera i đã hiệu chỉnh |
| take_image r p o i m | i đã hiệu chỉnh, hỗ trợ chế độ m; r ở p nhìn thấy o | r có ảnh (o, m); **i mất hiệu chỉnh** |
| communicate_image_data r l o m x y | r có ảnh (o, m); r ở x; lander ở y; x nhìn thấy y | goal `communicated_image_data o m` đạt |
</details>

**Câu hỏi tự kiểm tra:** Nếu cần 2 ảnh mà chỉ có 1 camera thì cần ít nhất mấy lần `calibrate`? *(Đáp: 2 — vì chụp xong là mất hiệu chỉnh.)*
Sau `drop`, rover còn gửi được dữ liệu mẫu vừa đổ không? *(Đáp: còn — `drop` chỉ làm trống kho, không xoá `have_soil_analysis`.)*

### 1.2. Đọc một problem nhỏ (`problems\e09.pddl`)

Mở file, ghi ra giấy:
- Có mấy rover, rover nào có camera? *(2 rover; chỉ `rover1` có `equipped_for_imaging`, mang `camera1`, `camera2`.)*
- Lander ở đâu? *(`waypoint1`.)* Những điểm nào nhìn thấy `waypoint1`? *(Tìm các dòng `(visible ? waypoint1)`: waypoint2, 3, 4, 5.)*
- Goal là gì? (kéo xuống cuối file, khối `:goal`).

### 1.3. Tự lập kế hoạch bằng tay, rồi so với máy

Thử tự viết chuỗi hành động cho e09. Gợi ý: rover1 đang ở `waypoint3`, mục tiêu hiệu chỉnh của camera1 là `objective2`,
của camera2 là `objective1`.

Sau đó chạy:
```bat
python -m planner.plan domain\domain.pddl problems\e09.pddl --search bfs
```
**Mong đợi:** `plan_length: 6`, `valid: true`, `expanded: 3746`. Kế hoạch: hiệu chỉnh 2 camera → chụp 2 ảnh
(high_res, low_res) → gửi 2 ảnh, tất cả đứng tại `waypoint3` (vì waypoint3 nhìn thấy lander).

**Bạn đã hiểu bài toán khi:** giải thích được vì sao kế hoạch tối ưu **không cần** `navigate` nào.

### 1.4. Một bài khó hơn: e03 (23 bước)
```bat
python -m planner.plan domain\domain.pddl problems\e03.pddl --search astar --h domain
```
Đọc kế hoạch và tự đếm từng loại hành động. Trả lời: vì sao có đúng **4 lần `drop`**?
*(Đáp: 1 rover, 1 kho chứa, cần lấy 5 mẫu (3 đất + 2 đá). Kho trống sẵn 1 lần, mỗi mẫu làm đầy kho → cần ít nhất 5 − 1 = 4 lần đổ.
Dữ liệu vẫn được giữ sau khi đổ, nên rover gửi được hết ở cuối.)*

---

## Phần 2 — Hiểu từng khâu pipeline (có lệnh kiểm tra)

Mở Python trong thư mục `btl` (`python`), dán từng đoạn.

### Khâu 1 — Parser: chữ PDDL → cấu trúc dữ liệu
```python
from planner.pddl_parser import parse_domain, parse_problem
D = parse_domain("domain/domain.pddl")
print(len(D.actions), [a.name for a in D.actions])
a = [x for x in D.actions if x.name == "take_image"][0]
print("params:", a.params); print("pre:", a.pre); print("add:", a.add); print("del:", a.delete)
```
**Mong đợi:** 9 action; `del` của take_image chứa `('calibrated', '?i', '?r')`.
**Kiểm tra parser có đúng không:** so từng dòng in ra với file PDDL. Một parser sai thường lộ ở chỗ: bỏ sót hiệu ứng `not`, đọc sai kiểu tham số.

### Khâu 2 — Grounding: thay biến bằng đối tượng
```python
from planner.grounding import ground
T = ground(D, parse_problem("problems/e09.pddl"))
print(len(T.facts), len(T.actions), len(T.static))
from collections import Counter; print(Counter(a.name.split()[0] for a in T.actions))
print([a.name for a in T.actions if a.name.startswith("navigate")][:5])
```
**Mong đợi:** 54 fact, 172 hành động, 70 fact tĩnh; navigate có 26 bản cụ thể.
**Vì sao không phải hàng nghìn?** Grounding ngây thơ: navigate có 2 rover × 5 × 5 = 50 tổ hợp; nhưng chỉ giữ tổ hợp có
`can_traverse` và `visible` đúng (fact **tĩnh**, không bao giờ đổi). Tự đếm trong file e09: rover1 có 14 dòng
`can_traverse`, rover2 có 12 → 26. ✔ Đây là cách **tự kiểm chứng grounding**.

### Khâu 3 — Tìm kiếm: BFS vs A\*
```bat
python -m planner.plan domain\domain.pddl problems\e03.pddl --search bfs
python -m planner.plan domain\domain.pddl problems\e03.pddl --search astar --h hmax
python -m planner.plan domain\domain.pddl problems\e03.pddl --search astar --h domain
```
| Cấu hình | Mong đợi |
|---|---|
| BFS | 23 bước, ~643 nghìn nút, ~10–13 s |
| A\* + h_max | 23 bước, ~364 nghìn nút, ~20 s (**chậm hơn BFS!**) |
| A\* + h_domain | 23 bước, **248 nút**, < 0,1 s |

**Phải hiểu được:** cả ba cùng 23 bước (cùng tối ưu); khác nhau ở **số nút mở rộng** = chất lượng dẫn đường của heuristic.
A\*+h_max chậm hơn BFS vì h_max giảm số nút chưa tới 2 lần nhưng mỗi lần tính h_max rất đắt.

### Khâu 4 — Heuristic: con số "còn bao nhiêu bước"
```python
from planner.heuristics import make_heuristic
T = ground(D, parse_problem("problems/e03.pddl"))
for h in ["goalcount", "hmax", "hadd", "hff", "domain"]:
    print(h, make_heuristic(h, T)(T, T.init))
```
**Mong đợi (e03, tối ưu thật h\* = 23):** goalcount 7 · h_max 4 · h_add 20 · h_FF 18 · **domain 22**.

**Bài tập quan trọng nhất — tính tay heuristic riêng miền cho e03** (`h = C + S + I + K + D + N`):
- C = số goal chưa đạt = **7**
- S = số mẫu cần lấy (3 đất + 2 đá) = **5**
- I = số ảnh cần chụp = **2**
- K = max(0, I − số camera đang hiệu chỉnh) = max(0, 2 − 0) = **2**
- D = max(0, S − số kho đang trống) = max(0, 5 − 1) = **4**
- N = max theo từng goal của quãng đường tối thiểu = **2**
- Tổng = 7 + 5 + 2 + 2 + 4 + 2 = **22** ≤ 23 ✔

Đếm trong kế hoạch tối ưu 23 bước: 7 communicate, 5 sample, 2 take_image, 2 calibrate, 4 drop, **3** navigate.
→ Thấy ngay heuristic chỉ hụt đúng 1 bước ở phần navigate (2 so với 3) — vì N lấy **max** theo từng goal, không cộng
quãng đường rover phải đi nối tiếp. Đây chính là **điểm yếu** được phân tích trong báo cáo (A\* hết giờ từ e21).

**Tự chứng minh admissible:** mỗi số hạng đếm **một loại hành động khác nhau**, và mỗi số hạng ≤ số hành động loại đó
trong mọi kế hoạch → tổng ≤ độ dài mọi kế hoạch → ≤ h\*. Nếu bạn nói lại được câu này bằng lời mình là đã nắm.

### Khâu 5 — Kiểm chứng kế hoạch
```python
from planner.validate import validate_plan
P = parse_problem("problems/e09.pddl")
print(validate_plan(D, P, ["take_image rover1 waypoint3 objective1 camera1 high_res"]))
```
**Mong đợi:** `(False, "Bước 1 (take_image …): thiếu precondition [('calibrated', 'camera1', 'rover1')]")`. Thử thêm `calibrate rover1 camera1 objective2 waypoint3`
lên trước: bước đó qua, nhưng kế hoạch vẫn sai vì chưa đạt goal.
**Vì sao validator phải độc lập với grounding?** Nếu grounding sai (ví dụ quên một hiệu ứng xoá), planner và validator
dùng chung code sẽ cùng sai và "tự chấm đúng cho mình".

### Khâu 6–7 — Thực nghiệm và báo cáo
```bat
python eval\runner.py --planners bfs astar_domain gbfs_hff --problems e03 e06 e09 --timeout 30 --out results\thu.csv
python eval\report.py --csv results\thu.csv --out results\thu_report
```
Mở `results\thu_report\report.md`. Đối chiếu từng ô với các lần chạy tay ở Khâu 3.

---

## Phần 3 — Checklist tự đánh giá pipeline (audit)

Mỗi mục: **câu hỏi → cách kiểm tra → tiêu chí đạt**. Đây là cách bạn "chấm" hệ thống thay vì tin lời Claude.

| # | Câu hỏi | Cách kiểm tra | Đạt khi |
|---|---|---|---|
| 1 | Dữ liệu có đúng nguồn, không bị sửa? | So `domain\domain.pddl`, `problems\e*.pddl` với https://github.com/ipc2023-learning/benchmarks (thư mục `rovers/`, `testing/easy/p03…p30`, `testing/medium/p01…p05`) | Giống hệt từng ký tự (dùng `fc` trên Windows) |
| 2 | Domain đáp ứng đề? | `python -m pytest -q tests\test_rovers.py -k "8_actions or pre_and_effect"` | 2 test pass; tự đếm 9 `(:action` |
| 3 | Parser đọc đúng? | Khâu 1: so từng action in ra với file | Khớp pre/add/del |
| 4 | Grounding đúng? | Khâu 2: tự đếm `can_traverse` = số navigate | 26 = 14 + 12 ở e09 |
| 5 | Kế hoạch có thật sự hợp lệ? | Kiểm bằng **VAL** (công cụ chuẩn, không phải code của nhóm): `python -m planner.plan … -o plan.txt` rồi `Validate domain.pddl e09.pddl plan.txt` | VAL báo "Plan valid" |
| 6 | "Tối ưu" có thật? | So độ dài A\*+h_domain với BFS (bài nhỏ) và với Fast Downward `astar(lmcut())` | Bằng nhau trên mọi bài cùng giải được |
| 7 | Heuristic admissible? | Khâu 4: h(s₀) ≤ h\* trên các bài BFS giải được; test `test_domain_heuristic_admissible_and_optimal` | Không bài nào h(s₀) > h\* |
| 8 | Thực nghiệm công bằng? | Đọc `eval\runner.py`: mỗi lần chạy 1 tiến trình riêng, cùng timeout, ghi đủ thời gian grounding + search | Có; ghi rõ máy, timeout, số lần lặp |
| 9 | Số trong báo cáo tái lập được? | Chạy lại `run_all.bat`, so `results\report\report.md` với bảng trong báo cáo | Sai khác chỉ ở thời gian (± vài %), không ở độ dài / số bài giải |
| 10 | Phân tích lỗi có căn cứ? | Mỗi ca trong bảng "Bài thất bại" của report: mở log, xem `status` (timeout / node_limit / unsolvable) | Nguyên nhân khớp trạng thái và số nút |

**Những điểm yếu đã biết của pipeline** (bạn nên tự xác nhận và nói trước khi bị hỏi):
- Số liệu hiện tại là chạy **sơ bộ 60 giây**, máy 2 nhân; đã có số Fast Downward chạy sơ bộ (60 giây); số chính thức: chạy `run_all.bat` trên máy nhóm (gói `up-fast-downward` được cài qua `setup_venv.bat`, không cần Docker; kiểm tra nhanh: `python eval\runner.py --planners fd_lmcut --problems e09 --timeout 60`).
- `node_limit` (dừng ở 5 triệu trạng thái để bảo vệ RAM) được tính là thất bại — hợp lý nhưng phải nói rõ.
- Heuristic riêng miền **chỉ viết cho Rovers**; Barman chỉ dùng heuristic tổng quát.
- Barman bản IPC 2011 có chi phí hành động (`:action-costs`); planner **bỏ qua chi phí, coi mỗi hành động = 1**
  → "tối ưu" ở Barman nghĩa là **ít bước nhất**, không phải chi phí nhỏ nhất theo IPC. Khi so với Fast Downward phải
  so cùng tiêu chí (độ dài kế hoạch).
- Python chậm hơn Fast Downward (C++) nhiều lần → so sánh công bằng nhất là **số nút mở rộng** và **độ dài kế hoạch**.

---

## Phần 3b — Thí nghiệm "mô hình PDDL sai" (tự làm lại để hiểu nhóm lỗi thứ 3)

```bat
python eval\model_error_experiment.py      :: -> results\model_error\report.md
```
Script cố tình làm sai domain theo 4 kiểu, chạy BFS trên domain **sai**, rồi kiểm chứng kế hoạch bằng domain **gốc**:

| Lỗi | Kết quả thật (e03, e06, e09, p02) | Bài học |
|---|---|---|
| M1 quên hiệu ứng xoá `(not (calibrated ?i ?r))` | Kế hoạch ngắn bất thường: 22/23, 19/20, 15/16 bước; bộ kiểm chứng báo sai ở bước chụp ảnh thứ hai (e09 không lộ vì mỗi camera chỉ chụp 1 lần) | Kế hoạch "ngắn hơn tối ưu" là dấu hiệu mô hình thiếu ràng buộc |
| M4 quên hiệu ứng thêm `(have_image …)` | Planner báo `unsolvable` ở cả 4 bài | Bài IPC luôn có nghiệm → vô nghiệm = lỗi mô hình |
| M2 bỏ điều kiện nhìn thấy lander khi gửi dữ liệu | Không lộ triệu chứng | **Lỗi tiềm ẩn**: kế hoạch tình cờ vẫn đúng, vài bài thử không đủ để chứng minh domain đúng |
| M3 bỏ `visible` trong `navigate` | Không lộ triệu chứng | Trong toàn bộ dữ liệu IPC 2023, mọi `can_traverse` đều kèm `visible` → điều kiện thừa |

Tự làm: sửa tay `domain\domain.pddl` theo M1 (nhớ sao lưu), chạy `python -m planner.plan … problems\e03.pddl --search bfs`, thấy
22 bước; rồi kiểm kế hoạch đó bằng domain gốc. Test tự động: `test_model_error_*` trong `tests\test_rovers.py`.

## Phần 4 — Bộ thứ hai: Barman (robot pha chế)

**Bài toán:** robot hai tay ở quầy bar phải pha các cocktail theo yêu cầu và rót vào đúng ly (shot). Mỗi cocktail
gồm 2 nguyên liệu; phải rót nguyên liệu vào bình lắc (shaker), lắc, rồi rót ra ly; dụng cụ bẩn phải rửa trước khi
dùng cho thứ khác. Nguồn: IPC 2011 (bản tối ưu `barman-opt11-strips`), 10 bài `b01…b10` = 2 bài mỗi nhóm kích thước
(3 → 8 cocktail cần phục vụ). Thư mục: `benchmarks\barman\`.

| Hành động (12) | Ý nghĩa |
|---|---|
| grasp / leave | cầm / đặt dụng cụ (cần tay rảnh / đang cầm) |
| fill-shot / refill-shot | rót nguyên liệu từ máy vào ly đang cầm, tay kia rảnh (ly sạch / ly đã dùng cho đúng nguyên liệu đó) |
| empty-shot / clean-shot | đổ ly đang cầm / rửa ly rỗng (cần tay kia rảnh) |
| pour-shot-to-clean-shaker / pour-shot-to-used-shaker | rót từ ly vào bình lắc sạch / đã có nguyên liệu (tăng mức trong bình) |
| shake | lắc khi bình có đúng 2 nguyên liệu của một cocktail (tay kia phải rảnh) |
| pour-shaker-to-shot | rót cocktail từ bình ra ly |
| empty-shaker / clean-shaker | đổ / rửa bình |

**Vì sao Barman khó:** mỗi cocktail cần ~10–14 hành động, có ràng buộc "hai tay" và "dụng cụ bẩn", nhiều trạng thái
tương đương (ly nào, tay nào) → không gian trạng thái rất lớn, nới lỏng xoá bỏ qua việc dụng cụ bẩn đi.

**Chạy thử:**
```bat
python -m planner.plan benchmarks\barman\domain.pddl benchmarks\barman\b02.pddl --search gbfs --h hff
python eval\runner.py --bench barman --timeout 300
```
Kết quả chạy sơ bộ: xem mục "Kết quả Barman" ở cuối tài liệu (được cập nhật sau khi chạy xong).

**Ý nghĩa trong báo cáo:** Barman trả lời câu "robot dịch vụ" của tên đề, và chứng minh lợi ích của PDDL — sang domain
mới **không sửa một dòng code tìm kiếm nào**, các heuristic h_max / h_add / h_FF dùng được ngay; đồng thời cho chất liệu
"thiếu heuristic tốt / không gian trạng thái quá lớn" cho phần phân tích lỗi.

---

## Phần 5 — Câu hỏi tự kiểm tra (trả lời được ≥ 10/12 là đã làm chủ)

1. Trạng thái trong planner được biểu diễn thế nào, vì sao dùng bitmask? *(Tập fact động → mỗi fact một bit; kiểm tra áp dụng được và sinh trạng thái mới bằng phép AND/OR rất nhanh, so sánh/hash trạng thái rẻ.)*
2. Fact tĩnh là gì, dùng để làm gì? *(Không xuất hiện trong effect nào; dùng để cắt hành động vô nghĩa khi grounding, không cần lưu trong trạng thái.)*
3. BFS tối ưu trong điều kiện nào? *(Mọi hành động chi phí bằng nhau.)*
4. Admissible là gì? Cho ví dụ heuristic không admissible trong hệ thống. *(h ≤ h\*; h_add, h_FF.)*
5. Vì sao h_max admissible mà h_add thì không? *(h_max lấy mục tiêu con đắt nhất — kế hoạch nào cũng phải đạt nó; h_add cộng dồn, đếm trùng hành động dùng chung.)*
6. Ở e03, h_max = 4 trong khi h\* = 23 — phần tri thức nào bị nới lỏng xoá làm mất? *(Mất hiệu chỉnh sau khi chụp, kho đầy, rover rời vị trí cũ.)*
7. Tính tay h_domain cho e09. *(C=2, S=0, I=2, K=2, D=0, N=0 → 6 = h\*.)*
8. WA\* với w = 2 bảo đảm gì? *(Độ dài ≤ 2 × tối ưu nếu h admissible — h_FF không admissible nên chỉ là "thường gần tối ưu".)*
9. GBFS khác A\* thế nào, vì sao kế hoạch dài hơn? *(Bỏ g, chỉ chạy theo h.)*
10. Ba nhóm nguyên nhân thất bại theo đề và mỗi nhóm có một ca cụ thể nào? *(Không gian trạng thái: BFS e12, Barman b05–b10; thiếu heuristic: A\*+h_max e12 trong khi A\*+h_domain giải được; mô hình sai: thí nghiệm M1 (kế hoạch 22 < 23 bước, bị kiểm chứng bắt) và M4 (báo vô nghiệm).)*
11. Vì sao validator phải tách khỏi grounding? (Khâu 5.)
12. Nếu A\*+h_domain và Fast Downward LM-cut cho độ dài khác nhau ở cùng một bài thì kết luận gì? *(Có lỗi: heuristic không admissible, hoặc parser/grounding sai, hoặc so khác tiêu chí — kiểm tra lại bằng VAL và BFS.)*

---

## Phần 6 — Lộ trình 4 buổi (học trước → làm → tự kiểm tra)

| Buổi | Học trước (đọc / xem) | Làm trong tài liệu này | Xong khi |
|---|---|---|---|
| 1 | Video CS188 Lecture 2–3; INF2D 16a–16c; AIMA ch.3 (mục A\*) | Phần 0, 0b, Phần 1 (đọc domain, e09 bằng tay, chạy BFS) | Giải thích được kế hoạch 6 bước của e09 và vì sao A\* tối ưu khi h admissible |
| 2 | AIMA ch.11; Planning.Wiki PDDL; Lab PDDL ICAPS 2020 (tự viết 1 domain nhỏ trên editor.planning.domains) | Phần 2, Khâu 1–3 (parser, grounding, so 3 cấu hình trên e03) | Tự đếm được 26 navigate; giải thích vì sao A\*+h_max chậm hơn BFS |
| 3 | Slide Basel D1–D2 (delete relaxation); Bonet & Geffner 2001 mục 1–4 | Khâu 4–5 (tính tay h_domain e03 = 22, thử validator) + 12 câu hỏi Phần 5 | Nói được chứng minh admissible bằng lời mình |
| 4 | Helmert 2006 mục 1–3; trang VAL | Phần 3 (audit: VAL, Fast Downward, `run_all.bat`) + Phần 4 (Barman) | Tự xác nhận được 10 mục checklist |

Tài liệu nền đi kèm: `De6_Kien_thuc_nen_va_Papers.md` (đọc tối thiểu: AIMA ch.11, Bonet & Geffner 2001, Hoffmann & Nebel 2001).

---

## Kết quả Barman (chạy sơ bộ)

Giới hạn 60 giây/bài, máy 2 nhân (số chính thức: chạy `run_all.bat`):

| Cấu hình | Giải được (10 bài) | Ghi chú |
|---|---|---|
| **Fast Downward LAMA** (baseline) | **10/10** | 48–117 bước, ~1 giây/bài (LAMA tối ưu theo *chi phí* IPC nên kế hoạch dài hơn theo số bước) |
| GBFS + h_FF | 4/10 (b01–b04) | 44, 37, 52, 52 bước; 4–15 giây |
| Fast Downward A\* + LM-cut | 0/10 | Tìm kiếm tối ưu bất lực trên Barman, kể cả planner C++ |
| WA\* + h_FF, A\* + h_FF, A\* + h_add, A\* + h_max | 0/10 | Hết giờ ngay từ b01 |
| BFS, A\* + blind | 0/10 | A\* + blind mở 1,8–2,9 triệu nút trong 60 giây vẫn chưa tới đích |

**Cách đọc:** Barman khó hơn Rovers rất nhiều với planner Python — đúng như các nghiên cứu ghi nhận. Đây là chất liệu
tốt cho phân tích lỗi ("không gian trạng thái quá lớn", "thiếu heuristic tốt"): heuristic tổng quát bỏ qua việc dụng
cụ bị bẩn và ràng buộc hai tay. Fast Downward LAMA giải 10/10 nhờ landmark + preferred operators — khoảng cách giữa planner Python tự cài và planner chuyên nghiệp là chất liệu cho mục hạn chế.
