# Benchmark hiệu năng — Priority Scheduling

Tài liệu tổng hợp phương pháp đo, môi trường, kết quả và cách tái lập cho
Non-preemptive (NP), Preemptive (P) và GUI. Số liệu chi tiết của đợt tối ưu NP nằm trong
[`../report/non-preemptive-optimization.md`](../report/non-preemptive-optimization.md).

## 1. Môi trường đo

| Thành phần | Giá trị |
|---|---|
| CPU | Intel Core i5-11400F |
| RAM | 15 GiB |
| OS | Ubuntu 24.04 |
| Compiler | GCC 13.3.0, 64-bit |
| Build | `CMAKE_BUILD_TYPE=Release` (`-O2 -DNDEBUG`) |
| Dữ liệu | sinh bằng `generate_perf --seed 42` |

Số liệu có thể lệch khi chạy trên máy khác. Khi so sánh phải giữ nguyên compiler, cờ build
và cùng bộ dữ liệu; **không dùng số đo bản Debug** để so với bảng dưới.

## 2. Dữ liệu benchmark

`generate_perf` sinh file CSV với:

- `arrival` ngẫu nhiên trong `[0, n]`;
- `burst` trong `[1, 20]`;
- `priority` trong `[1, 10]`;
- `pid` tăng theo dòng, seed mặc định `42`.

File được ghi vào `input/perf_<n>.csv` và đã nằm trong `.gitignore`; phải sinh lại trước khi đo.
Không dùng các tên cũ `perf_small.csv`, `perf_medium.csv`, `perf_large.csv`.

## 3. Cách đo

### 3.1. Build Release

```bash
cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release
cmake --build build-release -j4
```

### 3.2. Sinh dữ liệu

```bash
./build-release/generate_perf --out input --seed 42 --sizes 100000 1000000 2000000
```

Có thể truyền nhiều kích thước hơn, ví dụ `200000 500000`, hoặc bỏ `--sizes` để dùng bộ mặc định.

### 3.3. Non-preemptive — `benchmark_np`

```bash
./build-release/benchmark_np input/perf_1000000.csv 5
./build-release/benchmark_np input/perf_2000000.csv 5
```

- Đọc CSV một lần, chạy scheduler **5 lượt** (tham số thứ hai, mặc định 5).
- `steady_clock` chỉ bao quanh `NonPreemptiveScheduler::schedule`, gồm cấp phát kết quả;
  không tính đọc CSV, Metrics, checksum, in kết quả và hủy kết quả.
- stdout ghi từng lượt; stderr ghi trung bình, trung vị và peak RSS.
- Peak RSS là đỉnh bộ nhớ **toàn tiến trình**, có cả đọc CSV, không phải RAM riêng của scheduler.

### 3.4. Preemptive — `benchmark_runner`

```bash
./build-release/benchmark_runner input/perf_1000000.csv
```

- Đọc CSV, đo **một lượt** `PreemptiveScheduler::schedule` bằng `high_resolution_clock`.
- Không có trung bình/trung vị; muốn số ổn định hơn thì chạy lệnh nhiều lần và lấy trung bình thủ công.

### 3.5. GUI

GUI được đo thủ công ở chế độ offscreen, cửa sổ 1180×900, với file 1.000.000 dòng:

- thời gian nạp CSV;
- thời gian chạy NP riêng;
- thời gian chạy cả NP + P;
- thời gian vẽ lại cửa sổ;
- thời gian cuộn xuống dòng cuối;
- peak RSS.

Đây là số đo trải nghiệm GUI, không phải benchmark tự động trong `ctest`.

## 4. Kết quả

### 4.1. Non-preemptive và Preemptive

| Số tiến trình | NP (ms) | P (ms) |
|---:|---:|---:|
| 100.000 | 13,7 | 27 |
| 200.000 | — | 64 |
| 500.000 | — | 242 |
| 1.000.000 | 242 | 572 |
| 2.000.000 | 577 | — |

- NP: trung bình 5 lượt, peak RSS 1M = **106 MiB**, 2M = **255 MiB**.
- P: mỗi số là một lượt chạy `benchmark_runner`.
- Mục tiêu NP: 1M < 400 ms, 2M < 1.000 ms — đạt cả hai.
- P 1M = 572 ms nhờ mô phỏng theo sự kiện, nhanh hơn khoảng **11.500×** so với bản
  tick-by-tick cũ (311 giây cho 100.000 tiến trình).

### 4.2. GUI với 1.000.000 dòng

| Thao tác | Thời gian |
|---|---:|
| Nạp CSV | 272 ms |
| Chạy NP riêng | 251 ms |
| Chạy cả NP + P | 835 ms |
| Vẽ lại cửa sổ | 21 ms |
| Cuộn xuống dòng cuối | 1 ms |
| Peak RSS | 247 MiB |

## 5. So sánh với báo cáo tối ưu NP

[`non-preemptive-optimization.md`](../report/non-preemptive-optimization.md) đo trên máy khác
(Windows, Intel Core i7-1185G7, GNU C++ 16.2.0, Ninja Release) nên **không trộn trực tiếp**
với bảng Ubuntu ở trên:

| Số tiến trình | Bản gốc (ms) | Bản tối ưu (ms) | Mục tiêu |
|---:|---:|---:|---|
| 1.000.000 | 1.180,746 | 352,995 | < 400 ms |
| 2.000.000 | 2.787,690 | 889,527 | < 1.000 ms |

Kết luận của đợt tối ưu: nhanh hơn khoảng 3,35× ở 1M và 3,13× ở 2M, đạt cả hai ngưỡng.

## 6. Checklist khi đo lại

1. Dùng bản **Release**, cùng compiler và cùng máy với lần đo trước.
2. Sinh lại dữ liệu bằng `generate_perf` với cùng `--seed`.
3. Chạy NP với `benchmark_np <file> 5`; chạy P bằng `benchmark_runner` nhiều lần.
4. Ghi rõ CPU, RAM, OS, compiler, cờ build và kích thước dữ liệu.
5. Không so thời gian Debug với Release; không so peak RSS toàn tiến trình với RAM riêng.
6. Cập nhật lại bảng trong tài liệu này, `README.md` và báo cáo cuối nếu số liệu thay đổi.
