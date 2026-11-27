# Kết quả thực nghiệm

## Bộ bài toán (Rovers IPC 2023: e*/m* · Barman IPC 2011: b* · nhà hàng tự thiết kế: p*)

|     |   robot |   bàn |   khách |   món |   ngăn |   goal |   fact |   action ground |
|:----|--------:|------:|--------:|------:|-------:|-------:|-------:|----------------:|
| p01 |       1 |     1 |       1 |     1 |      1 |      3 |     38 |             226 |
| p02 |       1 |     2 |       1 |     2 |      1 |      5 |     46 |             274 |
| p03 |       1 |     2 |       1 |     2 |      2 |      6 |     53 |             285 |
| p04 |       1 |     3 |       2 |     2 |      2 |      7 |     62 |             336 |
| p05 |       1 |     3 |       2 |     4 |      2 |      9 |     72 |             358 |
| p06 |       1 |     4 |       2 |     4 |      2 |     10 |     71 |             279 |
| p07 |       1 |     4 |       3 |     6 |      3 |     13 |    103 |             481 |
| p08 |       1 |     5 |       3 |     6 |      3 |     14 |    105 |             438 |
| p09 |       2 |     6 |       4 |     8 |      4 |     18 |    182 |            1160 |
| p10 |       2 |     6 |       4 |    12 |      6 |     24 |    232 |            1408 |


## Coverage trên 10 bài đầu (p01–p10) — yêu cầu "tỷ lệ giải trên 10 bài"

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |        9 |         10 |           90 |
| gbfs_hff     |        9 |         10 |           90 |
| gbfs_domain  |        8 |         10 |           80 |
| wastar_hff   |        7 |         10 |           70 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        6 |         10 |           60 |
| fd_lmcut     |        6 |         10 |           60 |
| astar_hmax   |        4 |         10 |           40 |


## Coverage trên toàn bộ 10 bài, plan hợp lệ

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |        9 |         10 |           90 |
| gbfs_hff     |        9 |         10 |           90 |
| gbfs_domain  |        8 |         10 |           80 |
| wastar_hff   |        7 |         10 |           70 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        6 |         10 |           60 |
| fd_lmcut     |        6 |         10 |           60 |
| astar_hmax   |        4 |         10 |           40 |


## Thời gian tổng (s) — ô chữ = trạng thái thất bại

| problem   | astar_domain   | astar_hmax   | bfs     | fd_lama   | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:--------|:----------|:-----------|:--------------|:-----------|:-------------|
| p01       | 0.012          | 0.016        | 0.017   | 0.182     | 0.178      | 0.01          | 0.015      | 0.015        |
| p02       | 0.012          | 0.065        | 0.016   | 0.168     | 0.169      | 0.011         | 0.015      | 0.015        |
| p03       | 0.014          | 0.427        | 0.06    | 0.178     | 0.199      | 0.011         | 0.03       | 0.031        |
| p04       | 0.064          | 2.763        | 0.402   | 0.204     | 0.573      | 0.016         | 0.052      | 0.042        |
| p05       | 0.587          | timeout      | 6.301   | 0.162     | 5.691      | 0.022         | 0.091      | 0.078        |
| p06       | 6.225          | timeout      | 19.996  | 0.266     | 19.317     | 0.026         | 0.195      | 4.21         |
| p07       | timeout        | timeout      | timeout | 0.554     | timeout    | 0.211         | 0.196      | 0.169        |
| p08       | timeout        | timeout      | timeout | 0.815     | timeout    | 0.358         | 8.855      | timeout      |
| p09       | timeout        | timeout      | timeout | timeout   | timeout    | timeout       | 5.403      | timeout      |
| p10       | timeout        | timeout      | timeout | 1.222     | timeout    | timeout       | timeout    | timeout      |


## Độ dài plan

| problem   | astar_domain   | astar_hmax   | bfs   | fd_lama   | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:------|:----------|:-----------|:--------------|:-----------|:-------------|
| p01       | 10.0           | 10.0         | 10.0  | 10.0      | 10.0       | 10.0          | 10.0       | 10.0         |
| p02       | 18.0           | 18.0         | 18.0  | 18.0      | 18.0       | 18.0          | 18.0       | 18.0         |
| p03       | 20.0           | 20.0         | 20.0  | 24.0      | 20.0       | 20.0          | 22.0       | 22.0         |
| p04       | 28.0           | 28.0         | 28.0  | 33.0      | 28.0       | 32.0          | 39.0       | 32.0         |
| p05       | 37.0           | -            | 37.0  | 39.0      | 37.0       | 39.0          | 45.0       | 38.0         |
| p06       | 52.0           | -            | 52.0  | 63.0      | 52.0       | 60.0          | 57.0       | 52.0         |
| p07       | -              | -            | -     | 57.0      | -          | 86.0          | 70.0       | 62.0         |
| p08       | -              | -            | -     | 127.0     | -          | 110.0         | 104.0      | -            |
| p09       | -              | -            | -     | -         | -          | -             | 129.0      | -            |
| p10       | -              | -            | -     | 137.0     | -          | -             | -          | -            |


## Số node mở rộng

| problem   | astar_domain   | astar_hmax   | bfs       | fd_lama   | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:----------|:----------|:-----------|:--------------|:-----------|:-------------|
| p01       | 10.0           | 16.0         | 97.0      | 17.0      | 14.0       | 10.0          | 11.0       | 11.0         |
| p02       | 58.0           | 396.0        | 1216.0    | 40.0      | 118.0      | 35.0          | 21.0       | 21.0         |
| p03       | 114.0          | 2300.0       | 6945.0    | 53.0      | 281.0      | 60.0          | 99.0       | 101.0        |
| p04       | 1549.0         | 16125.0      | 49197.0   | 715.0     | 3101.0     | 137.0         | 201.0      | 130.0        |
| p05       | 13977.0        | -            | 639443.0  | 94.0      | 43053.0    | 298.0         | 181.0      | 206.0        |
| p06       | 170687.0       | -            | 1677507.0 | 11393.0   | 285308.0   | 599.0         | 1128.0     | 20365.0      |
| p07       | -              | -            | -         | 18966.0   | -          | 2673.0        | 228.0      | 452.0        |
| p08       | -              | -            | -         | 42570.0   | -          | 10930.0       | 35495.0    | -            |
| p09       | -              | -            | -         | -         | -          | -             | 3736.0     | -            |
| p10       | -              | -            | -         | 41592.0   | -          | -             | -          | -            |


## Chất lượng plan (độ dài tốt nhất / độ dài planner, 1.0 = tốt nhất)

| planner      |   quality |
|:-------------|----------:|
| astar_domain |     1     |
| astar_hmax   |     1     |
| bfs          |     1     |
| fd_lmcut     |     1     |
| wastar_hff   |     0.954 |
| fd_lama      |     0.919 |
| gbfs_domain  |     0.912 |
| gbfs_hff     |     0.908 |


## So sánh với baseline Fast Downward

| planner      | baseline   |   bài chung |   Δ độ dài TB (bước) |   số bài dài hơn baseline |   thời gian / baseline (median) |
|:-------------|:-----------|------------:|---------------------:|--------------------------:|--------------------------------:|
| astar_domain | fd_lmcut   |           6 |                 0    |                         0 |                            0.09 |
| astar_hmax   | fd_lmcut   |           4 |                 0    |                         0 |                            1.27 |
| bfs          | fd_lmcut   |           6 |                 0    |                         0 |                            0.5  |
| gbfs_domain  | fd_lmcut   |           6 |                 2.33 |                         3 |                            0.04 |
| gbfs_hff     | fd_lmcut   |           6 |                 4.33 |                         4 |                            0.09 |
| wastar_hff   | fd_lmcut   |           6 |                 1.17 |                         3 |                            0.09 |
| astar_domain | fd_lama    |           6 |                -3.67 |                         0 |                            0.2  |
| astar_hmax   | fd_lama    |           4 |                -2.25 |                         0 |                            1.39 |
| bfs          | fd_lama    |           6 |                -3.67 |                         0 |                            1.15 |
| gbfs_domain  | fd_lama    |           8 |                 0.5  |                         1 |                            0.09 |
| gbfs_hff     | fd_lama    |           8 |                -0.75 |                         3 |                            0.3  |
| wastar_hff   | fd_lama    |           7 |                -1.43 |                         1 |                            0.2  |


Δ độ dài > 0 = kế hoạch dài hơn baseline; so với `fd_lmcut` (tối ưu) thì Δ = 0 nghĩa là planner tự cài cũng ra kế hoạch tối ưu.

## Bài thất bại và nguyên nhân nghi ngờ (tự động, cần rà lại bằng tay)

| bài   | planner      | trạng thái   |   số nút đã mở | nguyên nhân nghi ngờ                                                                   |
|:------|:-------------|:-------------|---------------:|:---------------------------------------------------------------------------------------|
| p07   | astar_domain | timeout      | 457800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | astar_domain | timeout      | 547400         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | astar_domain | timeout      | 211600         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | astar_domain | timeout      | 114800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p05   | astar_hmax   | timeout      | 150000         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p06   | astar_hmax   | timeout      | 200600         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | astar_hmax   | timeout      |  78600         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | astar_hmax   | timeout      |  88800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | astar_hmax   | timeout      |  23800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | astar_hmax   | timeout      |  17400         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p07   | bfs          | timeout      |      1.971e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | bfs          | timeout      |      1.997e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | bfs          | timeout      |      1.542e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | bfs          | timeout      | 708000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | fd_lama      | timeout      |    nan         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | gbfs_domain  | timeout      | 695200         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p10   | gbfs_domain  | timeout      | 515400         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p10   | gbfs_hff     | timeout      |  15000         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p08   | wastar_hff   | timeout      |  98800         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p09   | wastar_hff   | timeout      |  13800         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p10   | wastar_hff   | timeout      |  14200         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |

