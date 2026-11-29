# Kết quả thực nghiệm

## Bộ bài toán (Rovers IPC 2023: e*/m* · Barman IPC 2011: b* · nhà hàng tự thiết kế: p*)

|     |   robot |   bàn |   khách |   món |   ngăn |   goal |   fact |   action ground |
|:----|--------:|------:|--------:|------:|-------:|-------:|-------:|----------------:|
| p01 |       1 |     1 |       1 |     1 |      1 |      3 |     58 |             525 |
| p02 |       1 |     2 |       1 |     2 |      1 |      5 |     75 |             914 |
| p03 |       1 |     2 |       1 |     2 |      2 |      6 |     82 |             946 |
| p04 |       1 |     3 |       2 |     2 |      2 |      7 |    100 |            1347 |
| p05 |       1 |     3 |       2 |     4 |      2 |      9 |    110 |            1423 |
| p06 |       1 |     4 |       2 |     4 |      2 |     10 |    108 |            1045 |
| p07 |       1 |     4 |       3 |     6 |      3 |     13 |    156 |            2449 |
| p08 |       1 |     5 |       3 |     6 |      3 |     14 |    161 |            2153 |
| p09 |       2 |     6 |       4 |     8 |      4 |     18 |    289 |            6982 |
| p10 |       2 |     6 |       4 |    12 |      6 |     24 |    313 |            5992 |


## Coverage trên 10 bài đầu (p01–p10) — yêu cầu "tỷ lệ giải trên 10 bài"

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |       10 |         10 |          100 |
| gbfs_domain  |        9 |         10 |           90 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        5 |         10 |           50 |
| fd_lmcut     |        5 |         10 |           50 |


## Coverage trên toàn bộ 10 bài, plan hợp lệ

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |       10 |         10 |          100 |
| gbfs_domain  |        9 |         10 |           90 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        5 |         10 |           50 |
| fd_lmcut     |        5 |         10 |           50 |


## Thời gian tổng (s) — ô chữ = trạng thái thất bại

| problem   | astar_domain   | bfs     |   fd_lama | fd_lmcut   | gbfs_domain   |
|:----------|:---------------|:--------|----------:|:-----------|:--------------|
| p01       | 0.018          | 0.025   |     0.136 | 0.143      | 0.026         |
| p02       | 0.027          | 0.036   |     0.165 | 0.178      | 0.027         |
| p03       | 0.064          | 0.163   |     0.152 | 0.388      | 0.045         |
| p04       | 0.302          | 1.721   |     0.185 | 3.769      | 0.075         |
| p05       | 0.756          | 20.714  |     0.212 | 23.737     | 0.086         |
| p06       | 6.458          | timeout |     0.387 | timeout    | 0.072         |
| p07       | timeout        | timeout |     0.301 | timeout    | 0.236         |
| p08       | timeout        | timeout |     1.162 | timeout    | 0.4           |
| p09       | timeout        | timeout |     1.441 | timeout    | 10.217        |
| p10       | timeout        | timeout |     3.488 | timeout    | timeout       |


## Độ dài plan

| problem   | astar_domain   | bfs   |   fd_lama | fd_lmcut   | gbfs_domain   |
|:----------|:---------------|:------|----------:|:-----------|:--------------|
| p01       | 8.0            | 8.0   |         8 | 8.0        | 8.0           |
| p02       | 19.0           | 19.0  |        25 | 19.0       | 19.0          |
| p03       | 24.0           | 24.0  |        27 | 24.0       | 29.0          |
| p04       | 36.0           | 36.0  |        36 | 36.0       | 41.0          |
| p05       | 42.0           | 42.0  |        46 | 42.0       | 53.0          |
| p06       | 46.0           | -     |        50 | -          | 48.0          |
| p07       | -              | -     |        70 | -          | 78.0          |
| p08       | -              | -     |       136 | -          | 92.0          |
| p09       | -              | -     |       118 | -          | 123.0         |
| p10       | -              | -     |       159 | -          | -             |


## Số node mở rộng

| problem   | astar_domain   | bfs       |   fd_lama | fd_lmcut   | gbfs_domain   |
|:----------|:---------------|:----------|----------:|:-----------|:--------------|
| p01       | 8.0            | 46.0      |         8 | 9.0        | 8.0           |
| p02       | 51.0           | 1385.0    |        39 | 123.0      | 49.0          |
| p03       | 351.0          | 12758.0   |        62 | 847.0      | 362.0         |
| p04       | 4445.0         | 124177.0  |        86 | 10615.0    | 696.0         |
| p05       | 11203.0        | 1568246.0 |      1152 | 55039.0    | 976.0         |
| p06       | 62942.0        | -         |      9375 | -          | 487.0         |
| p07       | -              | -         |       795 | -          | 2283.0        |
| p08       | -              | -         |     19154 | -          | 2408.0        |
| p09       | -              | -         |      7974 | -          | 73403.0       |
| p10       | -              | -         |     36898 | -          | -             |


## Chất lượng plan (độ dài tốt nhất / độ dài planner, 1.0 = tốt nhất)

| planner      |   quality |
|:-------------|----------:|
| astar_domain |     1     |
| bfs          |     1     |
| fd_lmcut     |     1     |
| gbfs_domain  |     0.924 |
| fd_lama      |     0.916 |


## So sánh với baseline Fast Downward

| planner      | baseline   |   bài chung |   Δ độ dài TB (bước) |   số bài dài hơn baseline |   thời gian / baseline (median) |
|:-------------|:-----------|------------:|---------------------:|--------------------------:|--------------------------------:|
| astar_domain | fd_lmcut   |           5 |                 0    |                         0 |                            0.12 |
| bfs          | fd_lmcut   |           5 |                 0    |                         0 |                            0.42 |
| gbfs_domain  | fd_lmcut   |           5 |                 4.2  |                         3 |                            0.12 |
| astar_domain | fd_lama    |           6 |                -2.83 |                         0 |                            1.03 |
| bfs          | fd_lama    |           5 |                -2.6  |                         0 |                            1.07 |
| gbfs_domain  | fd_lama    |           9 |                -2.78 |                         5 |                            0.34 |


Δ độ dài > 0 = kế hoạch dài hơn baseline; so với `fd_lmcut` (tối ưu) thì Δ = 0 nghĩa là planner tự cài cũng ra kế hoạch tối ưu.

## Bài thất bại và nguyên nhân nghi ngờ (tự động, cần rà lại bằng tay)

| bài   | planner      | trạng thái   |   số nút đã mở | nguyên nhân nghi ngờ                                                                   |
|:------|:-------------|:-------------|---------------:|:---------------------------------------------------------------------------------------|
| p07   | astar_domain | timeout      | 330800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | astar_domain | timeout      | 158600         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | astar_domain | timeout      | 158000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | astar_domain | timeout      | 115400         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p06   | bfs          | timeout      | 558000         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | bfs          | timeout      |      1.385e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | bfs          | timeout      | 293000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | bfs          | timeout      |      1.033e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | bfs          | timeout      | 424000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p06   | fd_lmcut     | timeout      |    nan         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | gbfs_domain  | timeout      | 485400         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |

