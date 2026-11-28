# Đề tài 6 – Lập kế hoạch hành động tự động bằng PDDL cho robot dịch vụ nhà hàng

## Bài toán

Một robot phục vụ trong nhà hàng phải tự lo trọn một lượt khách:

1. **Đón khách** ở cửa và **dẫn tới bàn** còn trống và đã sạch.
2. **Nhận order** tại bàn.
3. **Lấy món** ở bếp (đồ ăn) hoặc quầy bar (đồ uống) lên khay, rồi **phục vụ** đúng bàn.
4. Với bàn còn bát bẩn của khách trước: **dọn bát** lên khay, **trả bát** ở khu rửa, **lau bàn**.
5. Mỗi bước đi tốn pin. Hết pin thì về trạm **sạc**.

Khó ở chỗ khay chỉ có vài ngăn, và mỗi ngăn chứa *hoặc* một món sạch *hoặc* một chồng bát bẩn. Robot phải tự tính:
- một lượt nên bưng mấy món;
- tiện đường có nên thu bát luôn không;
- nên lau bàn nào trước để còn bàn xếp khách;
- lúc nào thì phải về sạc.

Nhà hàng là một **lưới ô vuông, mỗi ô chứa đúng một vật** (tường, sàn, cửa, bàn, bếp, quầy bar, khu rửa, trạm sạc), giống cách biểu diễn của Sokoban, VisitAll và Overcooked-AI. Robot đi từng ô sàn và tương tác với vật ở ô kề bên:

```
##B######
D.......K      # tường  . sàn  D cửa  T bàn  K bếp
#.T.T.T.#      B quầy bar  S khu rửa  C trạm sạc
#.......S
######C##
```

Bài toán: **tìm chuỗi hành động ngắn nhất để mọi món đã được phục vụ, mọi bàn sạch và khay trống.**

Hướng giải là lập kế hoạch dựa trên tri thức:
- Tri thức về nhà hàng được viết một lần bằng **PDDL**: hành động nào làm được khi nào, làm xong thì thế giới thay đổi ra sao.
- Một **planner tự cài đặt** tự tìm ra chuỗi hành động.
- Kết quả được so sánh với **Fast Downward**, planner chuẩn của cộng đồng.

## Đáp ứng yêu cầu đề

| Yêu cầu | Đáp ứng |
|---|---|
| Domain ≥ 8 hành động có tiền điều kiện, hiệu ứng | `nhahang/domain.pddl`: **10 hành động**: di, don-khach, xep-ban, nhan-order, lay-mon, phuc-vu, don-bat, tra-bat, lau-ban, sac-pin |
| ≥ 10 problem tăng dần | `nhahang/problems/p01…p10`, sinh bằng `nhahang/gen_problem.py` (seed cố định). Lưới từ 5×5 tới 7×9; từ 1 bàn – 1 món tới 6 bàn – 12 món – 2 robot |
| Tự cài thuật toán tìm kiếm | `planner/`: BFS, A*, Weighted A*, GBFS. Heuristic: h_max, h_add, h_FF và **heuristic riêng miền nhà hàng** (admissible) |
| Sinh kế hoạch tối ưu | BFS, A* + h_max, A* + heuristic riêng miền. Test xác nhận độ dài bằng BFS |
| So sánh Fast Downward | `fd_lama` và `fd_lmcut`, chạy qua gói pip `up-fast-downward` (không cần Docker) |
| Tỷ lệ giải 10 bài, thời gian, độ dài kế hoạch | `eval/runner.py` + `eval/report.py` → `results/report_nhahang/` |
| Phân tích lỗi (heuristic / không gian trạng thái / mô hình sai) | Bảng lỗi trong report, và `eval/model_error_experiment.py` cố ý làm sai domain |
| Giải trình PDDL vs Python | Báo cáo, mục 2.7 |

## Kết quả chính (sơ bộ, giới hạn 30 giây mỗi lần chạy)

Số bài giải được trên 10:

| Cấu hình | Giải được | Kế hoạch |
|---|---|---|
| Fast Downward LAMA (baseline) | 10/10 | không tối ưu |
| GBFS + heuristic riêng miền | 9/10 | không tối ưu |
| GBFS + h_FF (tự cài) | 8/10 | không tối ưu |
| WA* + h_FF | 7/10 | gần tối ưu |
| **A* + heuristic riêng miền** | **6/10** | **tối ưu** |
| BFS | 5/10 | tối ưu |
| Fast Downward A* + LM-cut (baseline) | 4/10 | tối ưu |
| A* + h_max | 4/10 | tối ưu |

So sánh với Fast Downward:
- Ở nhóm tối ưu, A* + heuristic riêng miền giải tới p06, **nhiều hơn LM-cut** (dừng ở p04), và cho kế hoạch dài đúng bằng LM-cut ở mọi bài cả hai cùng giải.
- Số nút phải mở ít hơn BFS 28–140 lần và ít hơn LM-cut khoảng 2,4 lần. Ví dụ bài p04: 4 561 nút, so với 11 460 của LM-cut và 132 708 của BFS.
- Ở nhóm nhanh, GBFS + heuristic riêng miền giải 9/10, cho kế hoạch ngắn hơn LAMA ở p08, p09; chỉ LAMA giải được p10.
- Mọi kế hoạch tìm được đều qua bộ kiểm chứng.

## Cấu trúc thư mục

```
nhahang/                     domain tự thiết kế
  domain.pddl                  10 hành động
  gen_problem.py               bộ sinh bài toán
  problems/p01..p10.pddl       10 bài tăng dần
  README.md                    thiết kế chi tiết từng hành động
hoc_mo_hinh_hoa_nhahang/     bài tập: bản mini 3 hành động để tự học mô hình hoá
web/                         demo giao diện miền nhà hàng (FastAPI + HTML/JS), mở bằng scripts\3_demo_nhahang.bat
assets/icons/                icon SVG dùng trong demo
demo_app.py                  demo giao diện riêng cho benchmark Rovers
scripts/                     file .bat đánh số theo thứ tự dùng (1 → 4)
planner/                     động cơ suy diễn tự cài đặt
  pddl_parser.py               đọc PDDL
  grounding.py                 thay biến bằng đối tượng, trạng thái = bitmask
  search.py                    BFS, A*, WA*, GBFS
  heuristics.py                h_max, h_add, h_FF, heuristic riêng miền
  validate.py                  kiểm chứng kế hoạch
  plan.py                      chạy từ dòng lệnh
eval/                        runner.py, report.py, model_error_experiment.py
domain/, problems/           benchmark Rovers (IPC 2023)
benchmarks/barman/           benchmark Barman (robot pha chế, IPC 2011)
tests/                       test tự động (pytest)
results/                     kết quả + bảng + biểu đồ
De6_Bao_cao_PDDL_Robot_Nha_Hang.docx   báo cáo
```

## Cài đặt (Windows, Python 3.10+)

```bat
scripts\1_setup_venv.bat     :: tạo .venv, cài thư viện, chạy test
.venv\Scripts\activate       :: mỗi lần mở terminal mới
```

## Chạy

```bat
:: giải 1 bài nhà hàng bằng A* + heuristic riêng miền
python -m planner.plan nhahang\domain.pddl nhahang\problems\p05.pddl --search astar --h domain
::   --search: bfs | astar | wastar | gbfs      --h: blind | hmax | hadd | hff | domain

:: sinh lại 10 bài
python nhahang\gen_problem.py --ladder nhahang\problems

:: toàn bộ thực nghiệm (nhà hàng, Rovers, Barman, mô hình sai) -> results\
scripts\2_run_all.bat

:: test
python -m pytest -q

:: demo giao diện (mở trình duyệt)
scripts\3_demo_nhahang.bat   :: nhà hàng, http://localhost:8000
scripts\4_demo_rovers.bat    :: Rovers,   http://localhost:8502
```

Hai demo là hai chương trình độc lập, có thể chạy cùng lúc. Demo nhà hàng là một trang: chọn bài và thuật toán, bấm chạy, rồi xem robot thực hiện kế hoạch trên sơ đồ lưới (phím ← → đi từng bước, Space để phát). Demo Rovers giữ nguyên cho benchmark chuẩn.

## Benchmark chuẩn dùng để kiểm chứng bộ giải

Domain nhà hàng do nhóm tự viết, nên bộ giải được kiểm tra thêm trên hai bộ dữ liệu công khai, dùng nguyên bản:

- **Rovers (IPC 2023 Learning Track).** Đội robot tự hành lấy mẫu, chụp ảnh và gửi dữ liệu về trạm. Domain có 9 hành động. Dùng 10 bài easy (`e03…e30`) và 5 bài medium (`m01…m05`). Nguồn: https://github.com/ipc2023-learning/benchmarks
- **Barman (IPC 2011).** Robot pha chế cocktail theo order của khách. Domain có 12 hành động, dùng 10 bài.

## Vì sao dùng PDDL thay vì viết thẳng Python

- **Tri thức tách khỏi thuật toán.** Cùng một planner chạy được nhà hàng, Rovers và Barman mà không sửa code tìm kiếm.
- **Thêm tính năng rất nhẹ.** Muốn robot biết lau bàn chỉ cần thêm một khối `:action` vài dòng. Domain đã lớn dần từ 3 lên 10 hành động mà thuật toán không phải sửa dòng nào.
- **Dùng chung chuẩn.** Cùng file PDDL chạy được Fast Downward và VAL, nên so sánh trực tiếp được với kết quả của cộng đồng.
- **Hạn chế:** khó biểu diễn số thực, thời gian và các tình huống bất định. Grounding cũng tốn bộ nhớ khi có nhiều đối tượng.
