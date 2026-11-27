# Kết quả thực nghiệm

## Bộ bài toán (Rovers IPC 2023: e* = testing/easy, m* = testing/medium · Barman IPC 2011: b*)

|     |   shot |   cocktail |   ingredient |   goal |   fact |   action ground |
|:----|-------:|-----------:|-------------:|-------:|-------:|----------------:|
| b01 |      4 |          3 |            3 |      3 |     74 |             438 |
| b02 |      4 |          3 |            3 |      3 |     74 |             438 |
| b03 |      5 |          4 |            3 |      4 |     94 |             578 |
| b04 |      5 |          4 |            3 |      4 |     94 |             578 |
| b05 |      6 |          5 |            3 |      5 |    116 |             730 |
| b06 |      6 |          5 |            3 |      5 |    116 |             730 |
| b07 |      8 |          6 |            3 |      7 |    157 |            1012 |
| b08 |      8 |          6 |            3 |      7 |    157 |            1012 |
| b09 |      9 |          7 |            3 |      8 |    184 |            1194 |
| b10 |      9 |          7 |            3 |      8 |    184 |            1194 |


## Coverage trên 10 bài đầu (b01–b10) — yêu cầu "tỷ lệ giải trên 10 bài"

| planner     |   solved |   problems |   coverage_% |
|:------------|---------:|-----------:|-------------:|
| fd_lama     |       10 |         10 |          100 |
| gbfs_hff    |        4 |         10 |           40 |
| astar_blind |        0 |         10 |            0 |
| astar_hadd  |        0 |         10 |            0 |
| astar_hff   |        0 |         10 |            0 |
| bfs         |        0 |         10 |            0 |
| astar_hmax  |        0 |         10 |            0 |
| fd_lmcut    |        0 |         10 |            0 |
| wastar_hff  |        0 |         10 |            0 |


## Coverage trên toàn bộ 10 bài, plan hợp lệ

| planner     |   solved |   problems |   coverage_% |
|:------------|---------:|-----------:|-------------:|
| fd_lama     |       10 |         10 |          100 |
| gbfs_hff    |        4 |         10 |           40 |
| astar_blind |        0 |         10 |            0 |
| astar_hadd  |        0 |         10 |            0 |
| astar_hff   |        0 |         10 |            0 |
| bfs         |        0 |         10 |            0 |
| astar_hmax  |        0 |         10 |            0 |
| fd_lmcut    |        0 |         10 |            0 |
| wastar_hff  |        0 |         10 |            0 |


## Thời gian tổng (s) — ô chữ = trạng thái thất bại

| problem   | astar_blind   | astar_hadd   | astar_hff   | astar_hmax   | bfs        |   fd_lama | fd_lmcut   | gbfs_hff   | wastar_hff   |
|:----------|:--------------|:-------------|:------------|:-------------|:-----------|----------:|:-----------|:-----------|:-------------|
| b01       | timeout       | timeout      | timeout     | timeout      | timeout    |     0.76  | timeout    | 12.097     | timeout      |
| b02       | timeout       | timeout      | timeout     | timeout      | timeout    |     0.814 | timeout    | 4.463      | timeout      |
| b03       | timeout       | timeout      | timeout     | timeout      | timeout    |     0.999 | timeout    | 15.247     | timeout      |
| b04       | timeout       | timeout      | timeout     | timeout      | node_limit |     0.719 | timeout    | 15.426     | timeout      |
| b05       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.051 | timeout    | timeout    | timeout      |
| b06       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.372 | timeout    | timeout    | timeout      |
| b07       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.323 | timeout    | timeout    | timeout      |
| b08       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.191 | timeout    | timeout    | timeout      |
| b09       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.128 | timeout    | timeout    | timeout      |
| b10       | timeout       | timeout      | timeout     | timeout      | node_limit |     1.116 | timeout    | timeout    | timeout      |


## Độ dài plan

| problem   | astar_blind   | astar_hadd   | astar_hff   | astar_hmax   | bfs   |   fd_lama | fd_lmcut   | gbfs_hff   | wastar_hff   |
|:----------|:--------------|:-------------|:------------|:-------------|:------|----------:|:-----------|:-----------|:-------------|
| b01       | -             | -            | -           | -            | -     |        48 | -          | 44.0       | -            |
| b02       | -             | -            | -           | -            | -     |        50 | -          | 37.0       | -            |
| b03       | -             | -            | -           | -            | -     |        70 | -          | 52.0       | -            |
| b04       | -             | -            | -           | -            | -     |        66 | -          | 52.0       | -            |
| b05       | -             | -            | -           | -            | -     |        77 | -          | -          | -            |
| b06       | -             | -            | -           | -            | -     |        93 | -          | -          | -            |
| b07       | -             | -            | -           | -            | -     |       115 | -          | -          | -            |
| b08       | -             | -            | -           | -            | -     |       103 | -          | -          | -            |
| b09       | -             | -            | -           | -            | -     |       110 | -          | -          | -            |
| b10       | -             | -            | -           | -            | -     |       117 | -          | -          | -            |


## Số node mở rộng

| problem   | astar_blind   | astar_hadd   | astar_hff   | astar_hmax   | bfs   |   fd_lama | fd_lmcut   | gbfs_hff   | wastar_hff   |
|:----------|:--------------|:-------------|:------------|:-------------|:------|----------:|:-----------|:-----------|:-------------|
| b01       | -             | -            | -           | -            | -     |       937 | -          | 25280.0    | -            |
| b02       | -             | -            | -           | -            | -     |       444 | -          | 10011.0    | -            |
| b03       | -             | -            | -           | -            | -     |      1003 | -          | 24036.0    | -            |
| b04       | -             | -            | -           | -            | -     |       722 | -          | 24059.0    | -            |
| b05       | -             | -            | -           | -            | -     |      1318 | -          | -          | -            |
| b06       | -             | -            | -           | -            | -     |      2325 | -          | -          | -            |
| b07       | -             | -            | -           | -            | -     |      2578 | -          | -          | -            |
| b08       | -             | -            | -           | -            | -     |      2628 | -          | -          | -            |
| b09       | -             | -            | -           | -            | -     |      3036 | -          | -          | -            |
| b10       | -             | -            | -           | -            | -     |      3057 | -          | -          | -            |


## Chất lượng plan (độ dài tốt nhất / độ dài planner, 1.0 = tốt nhất)

| planner     |   quality |
|:------------|----------:|
| gbfs_hff    |     1     |
| fd_lama     |     0.919 |
| astar_blind |   nan     |
| astar_hadd  |   nan     |
| astar_hff   |   nan     |
| astar_hmax  |   nan     |
| bfs         |   nan     |
| fd_lmcut    |   nan     |
| wastar_hff  |   nan     |


## So sánh với baseline Fast Downward

| planner   | baseline   |   bài chung |   Δ độ dài TB (bước) |   số bài dài hơn baseline |   thời gian / baseline (median) |
|:----------|:-----------|------------:|---------------------:|--------------------------:|--------------------------------:|
| gbfs_hff  | fd_lama    |           4 |               -12.25 |                         0 |                           15.59 |


Δ độ dài > 0 = kế hoạch dài hơn baseline; so với `fd_lmcut` (tối ưu) thì Δ = 0 nghĩa là planner tự cài cũng ra kế hoạch tối ưu.

## Bài thất bại và nguyên nhân nghi ngờ (tự động, cần rà lại bằng tay)

| bài   | planner     | trạng thái   |     số nút đã mở | nguyên nhân nghi ngờ                                                                   |
|:------|:------------|:-------------|-----------------:|:---------------------------------------------------------------------------------------|
| b01   | astar_blind | timeout      |      2.8714e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b02   | astar_blind | timeout      |      2.9314e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b03   | astar_blind | timeout      |      2.679e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b04   | astar_blind | timeout      |      2.6256e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b05   | astar_blind | timeout      |      2.353e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b06   | astar_blind | timeout      |      2.321e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b07   | astar_blind | timeout      |      2.0274e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b08   | astar_blind | timeout      |      2.0964e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b09   | astar_blind | timeout      |      1.9326e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b10   | astar_blind | timeout      |      1.8412e+06  | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b01   | astar_hadd  | timeout      |  88400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b02   | astar_hadd  | timeout      |  93200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b03   | astar_hadd  | timeout      |  48800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b04   | astar_hadd  | timeout      |  45800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b05   | astar_hadd  | timeout      |  32600           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b06   | astar_hadd  | timeout      |  34000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b07   | astar_hadd  | timeout      |  22000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b08   | astar_hadd  | timeout      |  24200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b09   | astar_hadd  | timeout      |  17600           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b10   | astar_hadd  | timeout      |  18400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b01   | astar_hff   | timeout      | 126200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b02   | astar_hff   | timeout      | 125000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b03   | astar_hff   | timeout      |  82200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b04   | astar_hff   | timeout      |  82400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b05   | astar_hff   | timeout      |  58000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b06   | astar_hff   | timeout      |  57000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b07   | astar_hff   | timeout      |  32600           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b08   | astar_hff   | timeout      |  31000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b09   | astar_hff   | timeout      |  28400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b10   | astar_hff   | timeout      |  27800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b01   | astar_hmax  | timeout      | 109600           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b02   | astar_hmax  | timeout      | 108200           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b03   | astar_hmax  | timeout      |  65600           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b04   | astar_hmax  | timeout      |  66000           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b05   | astar_hmax  | timeout      |  42400           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b06   | astar_hmax  | timeout      |  37400           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b07   | astar_hmax  | timeout      |  24600           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b08   | astar_hmax  | timeout      |  24800           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b09   | astar_hmax  | timeout      |  20400           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b10   | astar_hmax  | timeout      |  20000           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b01   | bfs         | timeout      |      4.469e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b02   | bfs         | timeout      |      4.487e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b03   | bfs         | timeout      |      3.262e+06   | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b04   | bfs         | node_limit   |      3.29116e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b05   | bfs         | node_limit   |      2.56645e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b06   | bfs         | node_limit   |      2.56915e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b07   | bfs         | node_limit   |      2.36891e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b08   | bfs         | node_limit   |      2.36891e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b09   | bfs         | node_limit   |      2.11984e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b10   | bfs         | node_limit   |      2.12128e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b01   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b02   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b03   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b04   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b05   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b06   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b07   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b08   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b09   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b10   | fd_lmcut    | timeout      |    nan           | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| b05   | gbfs_hff    | timeout      |  58000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b06   | gbfs_hff    | timeout      |  54800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b07   | gbfs_hff    | timeout      |  42800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b08   | gbfs_hff    | timeout      |  42000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b09   | gbfs_hff    | timeout      |  31000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b10   | gbfs_hff    | timeout      |  31400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b01   | wastar_hff  | timeout      | 120200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b02   | wastar_hff  | timeout      | 119000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b03   | wastar_hff  | timeout      |  78400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b04   | wastar_hff  | timeout      |  75000           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b05   | wastar_hff  | timeout      |  57800           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b06   | wastar_hff  | timeout      |  58200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b07   | wastar_hff  | timeout      |  35200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b08   | wastar_hff  | timeout      |  33200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b09   | wastar_hff  | timeout      |  28400           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| b10   | wastar_hff  | timeout      |  29200           | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |

