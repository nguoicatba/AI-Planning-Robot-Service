# Đề 6 — Kiến thức nền & Paper tham khảo

> Bài toán: lập kế hoạch tự động (classical planning) cho robot tự hành **Rovers** (domain + problem IPC 2023 Learning Track),
> tự cài tìm kiếm (BFS / A* / WA* / GBFS + heuristic, có heuristic riêng miền admissible), so sánh với Fast Downward.
> Domain tự thiết kế (robot dịch vụ nhà hàng, 10 hành động) nằm ở `nhahang/`.
> Mỗi mục ghi rõ: **cần hiểu gì → đọc gì → dùng ở đâu trong code/báo cáo**.

---

## Phần A — Kiến thức nền (học theo thứ tự)

| # | Khối kiến thức | Cần nắm được | Dùng ở đâu trong project |
|---|---|---|---|
| 1 | **Tìm kiếm trong không gian trạng thái** | State, action, transition, goal test; BFS, UCS; độ phức tạp O(b^d); `open list`/`closed list` | `planner/search.py` → `bfs()` |
| 2 | **Tìm kiếm heuristic** | f = g + h; A*, Weighted A* (f = g + w·h), GBFS (f = h); **admissible** (h ≤ h*) ⇒ A* tối ưu; **consistent**; reopening | `best_first()`; lập luận "chuỗi hành động tối ưu" |
| 3 | **Mô hình STRIPS** | Trạng thái = tập fact; action = (pre, add, del); closed-world assumption; áp dụng action: s' = (s \ del) ∪ add | `grounding.py` (bitmask state) |
| 4 | **PDDL** | `domain` vs `problem`; `:types`, `:predicates`, `:action`; predicate tĩnh vs động; rời rạc hoá tài nguyên (pin = level + `next`) | `nhahang/domain.pddl`, `nhahang/gen_problem.py` |
| 5 | **Grounding** | Thay biến bằng hằng; tỉa bằng predicate tĩnh; relaxed reachability → giảm số action ground | `ground()`; bảng n_facts / n_actions |
| 6 | **Độ phức tạp planning** | Plan existence của STRIPS mệnh đề là PSPACE-complete ⇒ không gian trạng thái bùng nổ theo số phòng/đồ vật | Phần phân tích lỗi "không gian trạng thái quá lớn" |
| 7 | **Delete relaxation** | Bỏ danh sách del ⇒ bài toán dễ; h⁺ (tối ưu relaxed, NP-hard); h_max (admissible), h_add (không admissible, thông tin tốt), h_FF (relaxed plan) | `heuristics.py` → `RelaxedHeuristic` |
| 8 | **Heuristic riêng miền (domain-specific)** | Dùng cấu trúc bài toán (khoảng cách BFS giữa các khu, số lay-mon/phuc-vu/don-bat/lau-ban bắt buộc); chứng minh admissible bằng cách tách các nhóm action rời nhau | `RestaurantHeuristic`, `RoversHeuristic` |
| 9 | **Planner hiện đại (baseline)** | Fast Downward: PDDL → SAS⁺ (biến đa trị) → search; LAMA (landmark + h_FF, satisficing); A* + LM-cut (tối ưu) | `eval/runner.py` → `fd_lama`, `fd_lmcut` |
| 10 | **Kiểm chứng & đánh giá** | Validate kế hoạch bằng mô phỏng (VAL); metric kiểu IPC: coverage, chất lượng (độ dài so với tốt nhất), thời gian, số nút mở | `validate.py`, `eval/report.py` |

**Lộ trình gợi ý (≈ 2 tuần):**
1. Ngày 1–3: khối 1–2 (AIMA ch.3) → tự chạy `--search bfs` và `--search astar --h blind` trên p01–p03.
2. Ngày 4–6: khối 3–5 (AIMA ch.11 + sách PDDL của Haslum) → đọc `domain.pddl`, chạy grounding, xem số fact/action.
3. Ngày 7–9: khối 6–8 (Bonet & Geffner; Hoffmann & Nebel) → so h_max / h_add / h_FF / domain trên p04–p07.
4. Ngày 10–12: khối 9–10 (Helmert 2006; Richter & Westphal 2010; Helmert & Domshlak 2009) → chạy Fast Downward (gói pip `up-fast-downward`), đọc `report.md`.

---

## Phần B — Paper & sách, chia theo vai trò trong báo cáo

### B1. Sách giáo trình (đọc trước)

| Tài liệu | Chương nên đọc | Vì sao |
|---|---|---|
| Russell & Norvig — *Artificial Intelligence: A Modern Approach*, 4th ed., 2020 | Ch.3 (search), Ch.11 (Automated Planning) | Nền BFS/A*/admissible + STRIPS/PDDL ở mức nhập môn |
| Haslum, Lipovetzky, Magazzeni, Muise — *An Introduction to the Planning Domain Definition Language*, Morgan & Claypool / Springer, 2019. DOI 10.1007/978-3-031-01584-7 | Ch.1–3 (PDDL rời rạc, modelling) | Sách chuẩn về PDDL và **kỹ thuật mô hình hoá** — dùng cho mục "vì sao PDDL" |
| Ghallab, Nau, Traverso — *Automated Planning: Theory and Practice*, Morgan Kaufmann, 2004 | Ch.2 (representation), Ch.4 (state-space planning) | Định nghĩa hình thức, có thể trích khi viết phần lý thuyết |
| Geffner & Bonet — *A Concise Introduction to Models and Methods for Automated Planning*, Morgan & Claypool, 2013 | Ch.2–3 | Ngắn gọn, giải thích heuristic từ relaxation rất rõ |

### B2. Nền tảng (trích trong phần Lý thuyết)

1. **Fikes & Nilsson (1971)** — *STRIPS: A new approach to the application of theorem proving to problem solving.* Artificial Intelligence 2(3–4):189–208. → Nguồn gốc mô hình pre/add/del.
2. **McDermott et al. (1998)** — *PDDL — The Planning Domain Definition Language, v1.2.* Yale CVC TR-98-003. Bản HTML: https://www.inf.ed.ac.uk/teaching/courses/propm/papers/pddl.html → Định nghĩa gốc của PDDL (IPC-1998).
3. **Fox & Long (2003)** — *PDDL2.1: An Extension to PDDL for Expressing Temporal Planning Domains.* JAIR 20:61–124. DOI 10.1613/jair.1129 → Trích khi nói hướng mở rộng (pin dạng số `:numeric-fluents`, thời gian).
4. **Hart, Nilsson & Raphael (1968)** — *A Formal Basis for the Heuristic Determination of Minimum Cost Paths.* IEEE Trans. SSC 4(2):100–107. DOI 10.1109/TSSC.1968.300136 → A* và định lý tối ưu khi h admissible.
5. **Pohl (1970)** — *Heuristic search viewed as path finding in a graph.* Artificial Intelligence 1(3–4):193–204. → Weighted A* (đánh đổi tối ưu lấy tốc độ).
6. **Bylander (1994)** — *The computational complexity of propositional STRIPS planning.* Artificial Intelligence 69(1–2):165–204. PDF: https://ai.dmi.unibas.ch/_files/teaching/hs19/po/misc/bylander-aij1994.pdf → Plan existence là PSPACE-complete; dùng để **giải thích vì sao p10–p15 khó cho tìm kiếm tối ưu**.

### B3. Heuristic (trích trong phần Phương pháp)

7. **Bonet & Geffner (2001)** — *Planning as heuristic search.* Artificial Intelligence 129(1–2):5–33. DOI 10.1016/S0004-3702(01)00108-4 → HSP, h_add, h_max. **Cài trong `RelaxedHeuristic(mode='max'|'add')`.**
8. **Hoffmann & Nebel (2001)** — *The FF Planning System: Fast Plan Generation Through Heuristic Search.* JAIR 14:253–302. DOI 10.1613/jair.855 · arXiv 1106.0675 → h_FF (relaxed plan), enforced hill-climbing, helpful actions. **Cài trong `mode='ff'`.**
9. **Haslum & Geffner (2000)** — *Admissible Heuristics for Optimal Planning.* AIPS 2000, pp.140–149. → Họ h^m (h_max = h¹); nền cho phần "admissible".
10. **Helmert & Domshlak (2009)** — *Landmarks, Critical Paths and Abstractions: What's the Difference Anyway?* ICAPS 19:162–169. DOI 10.1609/icaps.v19i1.13370 → Giới thiệu **LM-cut**, heuristic admissible dùng trong baseline `fd_lmcut`.
11. **Hoffmann (2005)** — *Where 'Ignoring Delete Lists' Works: Local Search Topology in Planning Benchmarks.* JAIR 24:685–758. → Giải thích vì sao h_FF/GBFS chạy tốt trên miền giao hàng/logistics (dùng cho phần phân tích kết quả).

### B4. Planner baseline và bộ dữ liệu (trích trong phần Thực nghiệm)

- **Taitler et al. (2024)** — *The 2023 International Planning Competition.* AI Magazine 45(2):280–296. DOI 10.1002/aaai.12169 → **nguồn domain + problem Rovers** dùng trong đề tài (IPC 2023 Learning Track). Kho dữ liệu: https://github.com/ipc2023-learning/benchmarks
- **Long & Fox (2003)** — *The 3rd International Planning Competition: Results and Analysis.* JAIR 20:1–59 → nguồn gốc domain Rovers (IPC-2002).


12. **Helmert (2006)** — *The Fast Downward Planning System.* JAIR 26:191–246. DOI 10.1613/jair.1705 · arXiv 1109.6051 → Kiến trúc translate → SAS⁺ → search; preferred operators, deferred evaluation.
13. **Richter & Westphal (2010)** — *The LAMA Planner: Guiding Cost-Based Anytime Planning with Landmarks.* JAIR 39:127–177. DOI 10.1613/jair.2972 → Cấu hình `lama-first` dùng làm baseline satisficing.
14. **Howey, Long & Fox (2004)** — *VAL: Automatic Plan Validation, Continuous Effects and Mixed Initiative Planning Using PDDL.* ICTAI 2004, pp.294–301. DOI 10.1109/ICTAI.2004.120 → Công cụ kiểm chứng kế hoạch; đối chiếu với `validate.py`.

### B5. Bài toán tương tự — robot lập kế hoạch bằng PDDL (trích trong Related Work)

15. **Cashmore et al. (2015)** — *ROSPlan: Planning in the Robot Operating System.* ICAPS 25:333–341. DOI 10.1609/icaps.v25i1.13699 → Khung nhúng PDDL planner vào robot thật (sinh problem từ cảm biến → plan → dispatch). Dùng để nói **hướng triển khai thực tế** của đề.
16. **Jiang, Zhang, Khandelwal & Stone (2019)** — *Task Planning in Robotics: an Empirical Comparison of PDDL-based and ASP-based Systems.* Frontiers of IT & EE 20(3). arXiv 1804.08229 → So sánh planner PDDL trên miền robot di chuyển trong toà nhà (cửa, phòng) — **rất gần đề của nhóm**, tham khảo cách bố trí thí nghiệm.
17. **Martín, Clavero, Matellán & Rodríguez (2021)** — *PlanSys2: A Planning System Framework for ROS2.* IROS 2021. → Phiên bản ROS2 của ý tưởng ROSPlan.
18. **Benchmark IPC liên quan** (không phải paper, dùng để so mô hình):
    - *Grid* (IPC-1998): robot, chìa khoá, ô bị khoá → giống `unlock-door`, `pick-key`.
    - *Logistics*, *Gripper* (IPC-1998/2000): nhặt/đặt/vận chuyển → giống `pick-up`, `deliver`.
    - *Rovers* (IPC-2002): tài nguyên năng lượng → giống pin rời rạc + `charge`.
    - Tra domain/problem gốc tại https://planning.domains (API & editor online).
19. *Ví dụ đồ án sinh viên cùng chủ đề:* "Automated Planning for Healthcare Logistics" (robot giao vật tư y tế, PDDL + Fast Downward/FF) — https://andreadecarlo.github.io/projects/automated_planning. **Chỉ để tham khảo cách trình bày, không trích như nguồn học thuật.**

---

## Phần C — Trích dẫn vào báo cáo thế nào

| Mục trong báo cáo | Trích |
|---|---|
| 1. Giới thiệu / bài toán | [1], [2], [15] |
| 2. Cơ sở lý thuyết (STRIPS, PDDL, độ phức tạp) | [1], [2], [6], sách Haslum 2019, AIMA ch.11 |
| 3. Phương pháp — thuật toán tìm kiếm | [4], [5], AIMA ch.3 |
| 3. Phương pháp — heuristic | [7], [8], [9], [10] (so sánh với LM-cut) |
| 4. Vì sao PDDL thay vì Python thuần | Haslum 2019 ch.1, [2], [15], [16] |
| 5. Thực nghiệm & baseline | [12], [13], [14] |
| 6. Phân tích lỗi | [6] (state space), [11] (khi nào delete relaxation tốt/kém) |
| 7. Related work | [15], [16], [17], [18] |

**Mẫu câu trích (IEEE):**
> Theo Bonet và Geffner [7], heuristic h_max là admissible vì chi phí của tập mục tiêu được ước lượng bằng chi phí của mục tiêu con đắt nhất trong bài toán nới lỏng.

**BibTeX nhanh cho 4 nguồn chính:**
```bibtex
@article{helmert2006fd, author={Helmert, Malte}, title={The Fast Downward Planning System},
  journal={Journal of Artificial Intelligence Research}, volume={26}, pages={191--246}, year={2006}, doi={10.1613/jair.1705}}
@article{hoffmann2001ff, author={Hoffmann, J{\"o}rg and Nebel, Bernhard},
  title={The {FF} Planning System: Fast Plan Generation Through Heuristic Search},
  journal={Journal of Artificial Intelligence Research}, volume={14}, pages={253--302}, year={2001}, doi={10.1613/jair.855}}
@article{bonet2001hsp, author={Bonet, Blai and Geffner, H{\'e}ctor}, title={Planning as heuristic search},
  journal={Artificial Intelligence}, volume={129}, number={1-2}, pages={5--33}, year={2001}, doi={10.1016/S0004-3702(01)00108-4}}
@inproceedings{helmert2009lmcut, author={Helmert, Malte and Domshlak, Carmel},
  title={Landmarks, Critical Paths and Abstractions: What's the Difference Anyway?},
  booktitle={Proc. ICAPS}, pages={162--169}, year={2009}, doi={10.1609/icaps.v19i1.13370}}
```

---

## Phần D — Đọc tối thiểu nếu thiếu thời gian (5 nguồn)

1. AIMA ch.11 — toàn cảnh planning (2–3 giờ)
2. Bonet & Geffner 2001, mục 1–4 — h_max/h_add (2 giờ)
3. Hoffmann & Nebel 2001, mục 1–4 — h_FF (2 giờ)
4. Helmert 2006, mục 1–3 — Fast Downward làm gì (1,5 giờ)
5. Haslum et al. 2019, ch.2 — viết PDDL đúng (2 giờ)

Đọc xong 5 nguồn này là đủ trả lời các câu hỏi phản biện hay gặp: *"Heuristic của em có admissible không?"*, *"Vì sao GBFS nhanh mà kế hoạch dài?"*, *"Fast Downward khác planner của em ở đâu?"*, *"Vì sao không viết thẳng Python?"*.
