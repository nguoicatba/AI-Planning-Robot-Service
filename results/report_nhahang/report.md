# Kết quả thực nghiệm

## Bộ bài toán (Rovers IPC 2023: e*/m* · Barman IPC 2011: b* · nhà hàng tự thiết kế: p*)

|     |   robot |   bàn |   khách |   món |   ngăn |   goal |   fact |   action ground |
|:----|--------:|------:|--------:|------:|-------:|-------:|-------:|----------------:|
| p01 |       1 |     1 |       1 |     1 |      1 |      3 |     50 |             525 |
| p02 |       1 |     2 |       1 |     2 |      1 |      5 |     62 |             914 |
| p03 |       1 |     2 |       1 |     2 |      2 |      6 |     69 |             946 |
| p04 |       1 |     3 |       2 |     2 |      2 |      7 |     82 |            1347 |
| p05 |       1 |     3 |       2 |     4 |      2 |      9 |     92 |            1423 |
| p06 |       1 |     4 |       2 |     4 |      2 |     10 |     87 |            1045 |
| p07 |       1 |     4 |       3 |     6 |      3 |     13 |    135 |            2449 |
| p08 |       1 |     5 |       3 |     6 |      3 |     14 |    131 |            2153 |
| p09 |       2 |     6 |       4 |     8 |      4 |     18 |    260 |            6982 |
| p10 |       2 |     6 |       4 |    12 |      6 |     24 |    284 |            5992 |


## Coverage trên 10 bài đầu (p01–p10) — yêu cầu "tỷ lệ giải trên 10 bài"

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |       10 |         10 |          100 |
| gbfs_domain  |        9 |         10 |           90 |
| gbfs_hff     |        8 |         10 |           80 |
| wastar_hff   |        7 |         10 |           70 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        5 |         10 |           50 |
| astar_hmax   |        4 |         10 |           40 |
| fd_lmcut     |        4 |         10 |           40 |


## Coverage trên toàn bộ 10 bài, plan hợp lệ

| planner      |   solved |   problems |   coverage_% |
|:-------------|---------:|-----------:|-------------:|
| fd_lama      |       10 |         10 |          100 |
| gbfs_domain  |        9 |         10 |           90 |
| gbfs_hff     |        8 |         10 |           80 |
| wastar_hff   |        7 |         10 |           70 |
| astar_domain |        6 |         10 |           60 |
| bfs          |        5 |         10 |           50 |
| astar_hmax   |        4 |         10 |           40 |
| fd_lmcut     |        4 |         10 |           40 |


## Thời gian tổng (s) — ô chữ = trạng thái thất bại

| problem   | astar_domain   | astar_hmax   | bfs     |   fd_lama | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:--------|----------:|:-----------|:--------------|:-----------|:-------------|
| p01       | 0.04           | 0.039        | 0.045   |     0.24  | 0.254      | 0.022         | 0.025      | 0.044        |
| p02       | 0.072          | 0.256        | 0.074   |     0.266 | 0.316      | 0.069         | 0.082      | 0.102        |
| p03       | 0.057          | 1.652        | 0.184   |     0.201 | 0.466      | 0.113         | 0.182      | 0.165        |
| p04       | 0.357          | 20.555       | 2.221   |     0.238 | 5.154      | 0.133         | 0.221      | 1.281        |
| p05       | 1.399          | timeout      | 29.407  |     0.298 | timeout    | 0.127         | 0.138      | 0.498        |
| p06       | 5.506          | timeout      | timeout |     0.434 | timeout    | 0.09          | 0.212      | 7.303        |
| p07       | timeout        | timeout      | timeout |     0.404 | timeout    | 0.351         | 5.928      | 25.686       |
| p08       | timeout        | timeout      | timeout |     0.951 | timeout    | 0.615         | 27.292     | timeout      |
| p09       | timeout        | timeout      | timeout |     1.994 | timeout    | 26.639        | timeout    | timeout      |
| p10       | timeout        | timeout      | timeout |     4.684 | timeout    | timeout       | timeout    | timeout      |


## Độ dài plan

| problem   | astar_domain   | astar_hmax   | bfs   |   fd_lama | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:------|----------:|:-----------|:--------------|:-----------|:-------------|
| p01       | 8.0            | 8.0          | 8.0   |         8 | 8.0        | 8.0           | 8.0        | 8.0          |
| p02       | 19.0           | 19.0         | 19.0  |        25 | 19.0       | 19.0          | 25.0       | 19.0         |
| p03       | 24.0           | 24.0         | 24.0  |        25 | 24.0       | 29.0          | 27.0       | 27.0         |
| p04       | 36.0           | 36.0         | 36.0  |        36 | 36.0       | 41.0          | 40.0       | 36.0         |
| p05       | 42.0           | -            | 42.0  |        46 | -          | 53.0          | 49.0       | 49.0         |
| p06       | 46.0           | -            | -     |        50 | -          | 48.0          | 50.0       | 50.0         |
| p07       | -              | -            | -     |        69 | -          | 78.0          | 96.0       | 69.0         |
| p08       | -              | -            | -     |        92 | -          | 88.0          | 107.0      | -            |
| p09       | -              | -            | -     |       145 | -          | 116.0         | -          | -            |
| p10       | -              | -            | -     |       163 | -          | -             | -          | -            |


## Số node mở rộng

| problem   | astar_domain   | astar_hmax   | bfs       |   fd_lama | fd_lmcut   | gbfs_domain   | gbfs_hff   | wastar_hff   |
|:----------|:---------------|:-------------|:----------|----------:|:-----------|:--------------|:-----------|:-------------|
| p01       | 8.0            | 8.0          | 46.0      |        11 | 9.0        | 8.0           | 8.0        | 8.0          |
| p02       | 51.0           | 362.0        | 1414.0    |        53 | 123.0      | 49.0          | 38.0       | 67.0         |
| p03       | 351.0          | 4133.0       | 13045.0   |        55 | 851.0      | 362.0         | 344.0      | 166.0        |
| p04       | 4561.0         | 39213.0      | 132708.0  |       140 | 11460.0    | 696.0         | 183.0      | 1182.0       |
| p05       | 11720.0        | -            | 1631095.0 |      1510 | -          | 977.0         | 76.0       | 408.0        |
| p06       | 68141.0        | -            | -         |     10031 | -          | 487.0         | 158.0      | 8742.0       |
| p07       | -              | -            | -         |      2746 | -          | 2484.0        | 2015.0     | 8433.0       |
| p08       | -              | -            | -         |     17822 | -          | 2384.0        | 22899.0    | -            |
| p09       | -              | -            | -         |     21913 | -          | 325624.0      | -          | -            |
| p10       | -              | -            | -         |     53895 | -          | -             | -          | -            |


## Chất lượng plan (độ dài tốt nhất / độ dài planner, 1.0 = tốt nhất)

| planner      |   quality |
|:-------------|----------:|
| astar_domain |     1     |
| astar_hmax   |     1     |
| bfs          |     1     |
| fd_lmcut     |     1     |
| wastar_hff   |     0.952 |
| fd_lama      |     0.931 |
| gbfs_domain  |     0.927 |
| gbfs_hff     |     0.858 |


## So sánh với baseline Fast Downward

| planner      | baseline   |   bài chung |   Δ độ dài TB (bước) |   số bài dài hơn baseline |   thời gian / baseline (median) |
|:-------------|:-----------|------------:|---------------------:|--------------------------:|--------------------------------:|
| astar_domain | fd_lmcut   |           4 |                 0    |                         0 |                            0.14 |
| astar_hmax   | fd_lmcut   |           4 |                 0    |                         0 |                            2.18 |
| bfs          | fd_lmcut   |           4 |                 0    |                         0 |                            0.31 |
| gbfs_domain  | fd_lmcut   |           4 |                 2.5  |                         2 |                            0.15 |
| gbfs_hff     | fd_lmcut   |           4 |                 3.25 |                         3 |                            0.18 |
| wastar_hff   | fd_lmcut   |           4 |                 0.75 |                         1 |                            0.28 |
| astar_domain | fd_lama    |           6 |                -2.5  |                         0 |                            0.89 |
| astar_hmax   | fd_lama    |           4 |                -1.75 |                         0 |                            4.59 |
| bfs          | fd_lama    |           5 |                -2.2  |                         0 |                            0.91 |
| gbfs_domain  | fd_lama    |           9 |                -1.78 |                         4 |                            0.56 |
| gbfs_hff     | fd_lama    |           8 |                 6.38 |                         5 |                            0.7  |
| wastar_hff   | fd_lama    |           7 |                -0.14 |                         2 |                            1.67 |


Δ độ dài > 0 = kế hoạch dài hơn baseline; so với `fd_lmcut` (tối ưu) thì Δ = 0 nghĩa là planner tự cài cũng ra kế hoạch tối ưu.

## Bài thất bại và nguyên nhân nghi ngờ (tự động, cần rà lại bằng tay)

| bài   | planner      | trạng thái   |   số nút đã mở | nguyên nhân nghi ngờ                                                                   |
|:------|:-------------|:-------------|---------------:|:---------------------------------------------------------------------------------------|
| p07   | astar_domain | timeout      | 230600         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | astar_domain | timeout      | 203600         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | astar_domain | timeout      | 119000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | astar_domain | timeout      |  83400         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p05   | astar_hmax   | timeout      |  36200         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p06   | astar_hmax   | timeout      |  64600         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | astar_hmax   | timeout      |  26200         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | astar_hmax   | timeout      |  20800         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | astar_hmax   | timeout      |   7000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | astar_hmax   | timeout      |   4200         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p06   | bfs          | timeout      |      1.518e+06 | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | bfs          | timeout      |      1.061e+06 | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | bfs          | timeout      | 831000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | bfs          | timeout      | 831000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | bfs          | timeout      | 287000         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p05   | fd_lmcut     | timeout      |    nan         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p06   | fd_lmcut     | timeout      |    nan         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p07   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p08   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p09   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | fd_lmcut     | timeout      |    nan         | không gian trạng thái quá lớn cho tìm kiếm TỐI ƯU (chỉ planner không tối ưu giải được) |
| p10   | gbfs_domain  | timeout      | 267400         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p09   | gbfs_hff     | timeout      |   1600         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p10   | gbfs_hff     | timeout      |   1800         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p08   | wastar_hff   | timeout      |   8600         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p09   | wastar_hff   | timeout      |   2000         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |
| p10   | wastar_hff   | timeout      |   2200         | thiếu heuristic đủ tốt (planner cùng loại khác giải được bài này)                      |

