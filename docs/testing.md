# Kiểm thử — Priority Scheduling

Tài liệu này tổng hợp chiến lược kiểm thử, cách chạy và ánh xạ từ đặc tả test case
sang file test thực tế. Đặc tả chi tiết nằm trong [`test-cases/`](test-cases/).

## 1. Tổng quan

- Framework: **doctest 2.4.11** (`tests/third_party/doctest.h`).
- Chạy qua **CTest** với 3 bộ độc lập.
- Tổng hiện tại: **99 test case / 112.740 assertion**, `ctest` **3/3 bộ pass**.
- Unit và integration test không cần Qt; GUI test chạy headless bằng
  `QT_QPA_PLATFORM=offscreen`.

| Bộ | Binary | Test case | Assertion | Phạm vi |
|---|---|---:|---:|---|
| Unit | `unit_tests` | 79 | 112.207 | CSV, Non-preemptive, Preemptive, Metrics, struct/invariant |
| Integration | `integration_tests` | 10 | 318 | Pipeline `CSV → scheduler → Metrics → ghi file → so fixture` |
| GUI | `gui_tests` | 10 | 215 | Nạp CSV, chạy NP/P, bảng kết quả, Gantt, xuất file, dữ liệu lớn |
| **Tổng** | **3 binary** | **99** | **112.740** | `ctest` 3/3 pass |

## 2. Cách chạy

Build kèm test (mặc định `BUILD_TESTING=ON`):

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure
```

Chạy trực tiếp từng bộ:

```bash
./build/unit_tests
./build/integration_tests
QT_QPA_PLATFORM=offscreen ./build/gui_tests
```

Lưu ý:

- CMake định nghĩa `PS_TEST_DATA_DIR` trỏ tới `tests/data`; test đọc fixture qua biến này,
  không dùng đường dẫn tuyệt đối của máy cá nhân.
- `ctest` đã đặt sẵn `QT_QPA_PLATFORM=offscreen` cho `gui_tests`.
- Có thể giới hạn test khi debug: `./build/unit_tests -tc="NP*"` (cú pháp doctest).

## 3. Ánh xạ đặc tả → file test → dữ liệu

| Đặc tả | File test | Dữ liệu đầu vào | Kết quả chuẩn |
|---|---|---|---|
| C01–C25 | `tests/unit/csv/csv_handler_test.cpp` | `tests/data/csv/` | `tests/data/ket_qua/csv/` |
| N01–N18 | `tests/unit/non-preemptive/non_preemptive_test.cpp`, `np_edge_test.cpp`, `np_regression_test.cpp` | `tests/data/non-preemptive/` | `tests/data/ket_qua/non-preemptive/` |
| P01–P18 | `tests/unit/preemptive/preemptive_test.cpp` | `tests/data/preemptive/` | `tests/data/ket_qua/preemptive/` |
| M01–M07, invariant, struct | `tests/unit/leader/metrics_test.cpp`, `invariants_test.cpp`, `structs_test.cpp` | `tests/data/leader/` | `tests/data/ket_qua/leader/` |
| I01–I08 | `tests/integration/ket_qua_test.cpp` | `tests/data/leader/` | `tests/data/ket_qua/leader/` |
| U01–U16 (đặc tả) | `tests/gui/gui_test.cpp` (10 test tự động) | `tests/data/gui/` | `tests/data/ket_qua/gui/` |

Ghi chú:

- GUI có 16 case đặc tả U01–U16 nhưng 10 test tự động, một số case được gộp trong cùng
  một `TEST_CASE` (ví dụ nạp CSV + giữ dữ liệu cũ, chạy hai thuật toán + averages + so sánh).
- B01–B06 trong [`test-cases/gui.md`](test-cases/gui.md) là đặc tả benchmark GUI, không phải
  test tự động; số đo tương ứng nằm trong [`benchmark.md`](benchmark.md).

## 4. Nguyên tắc viết test

- **Expected vs actual rõ ràng**: kết quả scheduler so từng trường CT/TAT/WT/RT và từng đoạn
  Gantt với fixture trong `tests/data/ket_qua/`.
- **Không ghi vào `output/`**: test dùng `std::filesystem::temp_directory_path()` hoặc
  `QTemporaryDir`.
- **Lỗi CSV**: chỉ so số dòng và tên trường, không so nguyên câu thông báo.
- **Giữ thứ tự input**: test tie-break kiểm tra thứ tự dòng CSV, không phụ thuộc `pid`.
- **Không phụ thuộc máy**: không hard-code đường dẫn tuyệt đối, không cần mạng.
- **Chạy đủ 3 bộ trước khi commit**: `ctest --test-dir build --output-on-failure`.

## 5. Kết quả lần chạy gần nhất

Ngày 2026-12-02, Linux, bản Release:

```text
unit_tests        79 test case / 112.207 assertion   Passed
integration_tests 10 test case /    318 assertion   Passed
gui_tests         10 test case /    215 assertion   Passed
ctest             3/3 bộ pass, 0 failed, 0 skipped
```

## 6. Khi thêm test mới

1. Đặt file trong `tests/unit/<khu vực>/` hoặc `tests/integration/`, `tests/gui/`.
   CMake tự gom file `tests/unit/*.cpp` và `tests/integration/*.cpp` (không cần sửa CMake);
   riêng GUI phải thêm file vào target `gui_tests` trong `CMakeLists.txt` vì target này
   liệt kê nguồn tường minh.
2. Dùng `TEST_CASE("...")`, include `doctest.h`.
3. Đọc dữ liệu qua `PS_TEST_DATA_DIR`, không hard-code đường dẫn.
4. Thêm fixture vào `tests/data/...` và kết quả chuẩn vào `tests/data/ket_qua/...`.
5. Cập nhật đặc tả trong `docs/test-cases/` và bảng số lượng trong tài liệu này + `README.md`
   + báo cáo cuối nếu tổng số test thay đổi.
