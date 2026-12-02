# Priority Scheduling

Đề tài **OS_SCH_03 — Priority scheduling: non-preemptive và preemptive**: mô phỏng/hiển thị hai biến thể **lập lịch CPU theo độ ưu tiên**
trên cùng một bộ dữ liệu:

- **Non-preemptive** — tiến trình đã được chọn CPU thì chạy hết Burst Time, không bị ngắt
- **Preemptive** — tiến trình ưu tiên cao hơn đến thì giành CPU ngay

Chương trình đọc danh sách tiến trình từ **CSV**, kiểm tra hợp lệ, tính các chỉ số
thời gian (CT, TAT, WT, RT), hiển thị bảng kết quả và **Gantt Chart trên màn hình**,
xuất kết quả ra **CSV**. Giao diện desktop viết bằng **Qt6 Widgets** (không phải console / Web App).

> Trạng thái: **hoàn thành**. Core CSV, Non-preemptive, Preemptive, GUI, integration test
> và benchmark đều xong. `ctest` chạy 3 bộ (79 + 10 + 10 case) và pass toàn bộ; GUI hiển
> thị đủ file 1.000.000 dòng. Báo cáo cuối ở [`report/report.md`](report/report.md)
> (PDF: [`report/report.pdf`](report/report.pdf)) và
> [`report/full_project_report.md`](report/full_project_report.md) (Word:
> [`report/full_project_report.docx`](report/full_project_report.docx)).
> Giải thích trực quan thuật toán: [`docs/interactive_priority_scheduling.html`](docs/interactive_priority_scheduling.html).
> CSV lỗi để thử phần báo lỗi của GUI nằm trong [`input/bad_*.csv`](input).

## Công nghệ

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | C++17 |
| Build | CMake ≥ 3.21 |
| Giao diện | Qt6 Widgets (6.4+) — desktop, ưu tiên Windows, chạy được trên Linux |
| Kiểm thử | doctest (unit), benchmark hiệu năng |

## Cấu trúc dự án

```
src/
  main.cpp
  core/       Process, ScheduleResult, GanttSegment,
              NonPreemptiveScheduler, PreemptiveScheduler, Metrics
  io/         CsvHandler — đọc/ghi CSV
  ui/         MainWindow, GanttChart, ProcessTableModel (Qt)
  benchmark_main.cpp — runner đo hiệu năng (target benchmark_runner)
tools/        generate_perf.cpp, benchmark_np.cpp — sinh dữ liệu và đo NP
samples/      sample.csv, sample_20.csv
input/        sample.csv, sample_20.csv
output/       5 CSV kết quả mẫu
report/       báo cáo cuối (report, full_project_report) + non-preemptive-optimization.md
tests/
  unit/       csv, non-preemptive, preemptive, leader
  gui/        test GUI Qt (headless)
  integration/
  data/       input + ket_qua/ (expected results)
  third_party/doctest.h
docs/
  README.md (mục lục), api.md, conventions.md, algorithms.md,
  csv-handler.md, NonPreemptive.md, Preemptive.md,
  GUI.md, testing.md, benchmark.md, plan.md,
  interactive_priority_scheduling.html, test-cases/
```

Mục lục tài liệu: [docs/README.md](docs/README.md)

Quy ước chung của nhóm: [docs/conventions.md](docs/conventions.md)

## Cài đặt

### Windows (môi trường chính)

1. **Cài Qt 6.x**
   - Tải [Qt Online Installer](https://www.qt.io/download-qt-installer).
   - Khi cài, chọn module **Qt 6.x Desktop** và bộ compiler tương ứng:
     - **MinGW 64-bit** (khuyên dùng nếu chưa quen), hoặc
     - **MSVC 2019/2022** (nếu đã có Visual Studio).
   - Ghi lại đường dẫn cài Qt, ví dụ `C:\Qt\6.7.2\mingw_64`.

2. **Cài CMake**
   - Tải bản chính thức: https://cmake.org/download/ → chọn *"Add CMake to the system PATH"* khi cài.

3. **Clone repo**
   ```bat
   git clone https://github.com/Hhanguu/PriorityScheduling.git
   cd PriorityScheduling
   ```

4. **Build — cách dễ nhất (Qt Creator)**
   - Mở Qt Creator → *Open Project* → chọn `CMakeLists.txt` trong thư mục repo.
   - Chọn Kit đã cài ở bước 1 (MinGW hoặc MSVC) → cấu hình đến khi *Configure Complete*.
   - Nhấn nút Run (mũi tên xanh) để build + chạy.

5. **Build bằng dòng lệnh (tùy chọn)**
   ```bat
   cmake -S . -B build -DCMAKE_PREFIX_PATH=C:\Qt\6.7.2\mingw_64
   cmake --build build --config Debug
   ```
   Thay `CMAKE_PREFIX_PATH` bằng đường dẫn Qt của máy bạn. Nếu dùng MinGW, thêm thư mục `bin` của MinGW (ví dụ `C:\Qt\Tools\MinGW132_64\bin`) vào PATH trước khi build.

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install qt6-base-dev cmake g++ git
```

### Lỗi thường gặp

| Thông báo | Nguyên nhân / cách sửa |
|---|---|
| `Could not find a package configuration file provided by "Qt6"` | Sai hoặc thiếu `CMAKE_PREFIX_PATH` (Windows) hoặc chưa cài `qt6-base-dev` (Linux) |
| `No CMAKE_CXX_COMPILER could be found` | Chưa cài compiler (g++ / MinGW / MSVC), hoặc PATH chưa có |
| Lỗi moc/autogen khi build trên Windows | Đang trộn 2 kit (MSVC + MinGW) — dùng lại đúng 1 kit đã chọn ở Qt Creator |

## Chạy chương trình

Sau khi build xong:

**Qt Creator:** nhấn Run.

**Dòng lệnh — Linux:**
```bash
./build/PriorityScheduling
```

**Dòng lệnh — Windows (MinGW):**
```bat
build\PriorityScheduling.exe
```

**Windows (MSVC):**
```bat
build\Debug\PriorityScheduling.exe
```

## Demo

- **Video báo cáo/demo đầy đủ (Final Project):** https://www.youtube.com/watch?v=Gb5iO-2dJhc
- **Clip demo ngắn (2:19, chưa thuyết minh):** https://www.youtube.com/watch?v=X099N5kWD74

Kịch bản demo 2–3 phút (không cần thuyết minh, thêm caption chữ):

1. Nạp `samples/sample.csv` (10 tiến trình).
2. Chọn **Cả hai + so sánh** → bấm **Chạy lập lịch**.
3. Xem bảng kết quả CT/TAT/WT/RT, Gantt chart và bảng so sánh NP/P.
4. Bấm **Xuất file kết quả** → mở thư mục, kiểm tra 5 file CSV.
5. Nạp một CSV sai header (sửa dòng đầu của `samples/sample.csv`) → xem thông báo lỗi,
   dữ liệu cũ vẫn được giữ.
6. Nạp `input/perf_10000.csv` → xem nhãn `Benchmark` (P khoảng 2 giây ở bản Release).

Lưu ý: clip demo ngắn quay bằng bản **Debug** nên số đo trong video lớn hơn bảng 8 trong báo cáo
(NP chậm hơn ~2,7 lần, P chậm hơn ~4,4 lần). Số Release dùng trong báo cáo.

## Dữ liệu đầu vào

File CSV, header cố định `pid,arrival,burst,priority` (ưu tiên: số nhỏ = ưu tiên cao):

```
pid,arrival,burst,priority
1,0,5,3
2,1,3,2
3,2,8,1
```

Thứ tự dòng quyết định khi các tiến trình hòa điểm — chương trình không sắp xếp lại dữ liệu.
Chi tiết ràng buộc và quy tắc hòa: [docs/conventions.md](docs/conventions.md).

Mẫu có sẵn: `input/sample.csv` (10 tiến trình) và `input/sample_20.csv` (20 tiến trình).
`samples/` giữ bản gốc dùng cho test và benchmark.

## Dữ liệu đầu ra

Sau khi chạy, chương trình ghi vào thư mục bạn chọn. Chế độ **Cả hai** ghi 5 file;
chế độ chạy riêng chỉ ghi 2 file của thuật toán đó.

| File | Nội dung |
|---|---|
| `np_result.csv` | CT, TAT, WT, RT của từng tiến trình (non-preemptive) |
| `np_gantt.csv` | các đoạn Gantt (pid = -1 là IDLE) |
| `p_result.csv` | như trên, cho preemptive |
| `p_gantt.csv` | Gantt của preemptive |
| `comparison.csv` | trung bình WT, TAT, RT của hai thuật toán cạnh nhau |

`output/` đang có sẵn 5 file mẫu ứng với `input/sample.csv`:
`np_result.csv`, `np_gantt.csv`, `p_result.csv`, `p_gantt.csv`, `comparison.csv`.

Bảng trong GUI hiển thị đủ mọi dòng của file, kể cả hàng triệu tiến trình: hai bảng dùng
`QTableView` với model ảo nên chỉ dựng những ô đang nhìn thấy. Nhãn phía dưới cho biết tổng số
dòng đầu vào và số dòng kết quả.

Gantt nằm trong khung cuộn ngang: mỗi đoạn giữ tối thiểu 12 px nên khi có hàng nghìn đoạn,
khung sẽ rộng ra và hiện thanh kéo ở đáy — kéo sang phải để xem các đoạn sau thay vì bị dồn
thành một vệt màu. Trục thời gian dưới thanh bar tự đánh mốc theo vùng đang nhìn thấy. Với
dữ liệu quá lớn (trên ~1 triệu đoạn) widget chuyển sang chế độ vẽ thu gọn theo từng cột pixel.

Chọn **Chế độ chạy**:

- **Chỉ Non-Preemptive** — chỉ chạy NP, xuất `np_result.csv`, `np_gantt.csv`.
- **Chỉ Preemptive** — chỉ chạy P, xuất `p_result.csv`, `p_gantt.csv`.
- **Cả hai + so sánh** — chạy cả hai, xuất đủ 5 file.

## Kiểm thử và hiệu năng

Build kèm test (mặc định `BUILD_TESTING=ON`):

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Hoặc chạy trực tiếp từng bộ test:

```bash
./build/unit_tests
./build/integration_tests
```

- Framework: **doctest** (`tests/third_party/doctest.h`), mỗi bộ test có `doctest_main.cpp` riêng.
- Unit test: `tests/unit/<thành viên>/` — expected vs actual cho case bình thường, IDLE, hòa điểm, preemption, input lỗi.
- Preemptive: đủ P01–P18 (`tests/unit/preemptive/preemptive_test.cpp`), so từng đoạn Gantt, CT/TAT/WT/RT và averages với fixture trong `tests/data/ket_qua/preemptive/`.
- Integration test: `tests/integration/` — pipeline `CSV → 2 scheduler → Metrics → ghi file`.
- GUI test: `tests/gui/` — 10 test / 215 assertion, chạy headless qua `QT_QPA_PLATFORM=offscreen`.
- Tổng hiện tại: `unit_tests` 79 case / 112.207 assertion, `integration_tests` 10 / 318,
  `gui_tests` 10 / 215 — `ctest` chạy 3/3 bộ, không skip.
- Benchmark: sinh dữ liệu bằng `./build/generate_perf`, đo bằng `./build/benchmark_runner <file.csv>`
  (preemptive) và `./build/benchmark_np <file.csv> [runs]` (non-preemptive). Bản Release trên
  i5-11400F: NP 100k = 13,7 ms, 1M = 242 ms, 2M = 577 ms; P 100k = 27 ms, 1M = 572 ms.
  Chi tiết trong `report/non-preemptive-optimization.md` và mục 7 của `docs/Preemptive.md`.
- Test cuối do Leader nghiệm thu: chạy `samples/sample.csv` qua cả hai thuật toán, đối chiếu `output/` với bảng chuẩn trong `docs/conventions.md`.

## Tài liệu và phân công

| Tài liệu | Nội dung |
|---|---|
| [docs/README.md](docs/README.md) | Mục lục tài liệu và thứ tự đọc |
| [docs/api.md](docs/api.md) | Hợp đồng API v1.0 + bảng kết quả chuẩn |
| [docs/conventions.md](docs/conventions.md) | Quy ước chung — pháp nhân: Leader |
| [docs/testing.md](docs/testing.md) | Tổng quan kiểm thử, cách chạy, map test ID → file |
| [docs/benchmark.md](docs/benchmark.md) | Phương pháp đo và kết quả benchmark NP/P/GUI |
| [docs/test-cases/](docs/test-cases/) | Bộ test case chia theo thành viên |
| [docs/algorithms.md](docs/algorithms.md) | Pseudocode và flowchart hai thuật toán |
| [docs/plan.md](docs/plan.md) | Kế hoạch 8 tuần và trạng thái |
| [docs/csv-handler.md](docs/csv-handler.md) | Module CSV I/O |
| [docs/NonPreemptive.md](docs/NonPreemptive.md) | Thuật toán non-preemptive |
| [docs/Preemptive.md](docs/Preemptive.md) | Thuật toán preemptive |
| [docs/GUI.md](docs/GUI.md) | Giao diện Qt |

Nhánh git: `feature/csv`, `feature/non-preemptive`, `feature/preemptive`, `feature/gui` → PR vào `main`
(đã merge qua PR #37–#39; PR #40 là bản sửa GUI sau merge).
Mỗi thành viên commit đều đặn hằng tuần và ghi rõ nội dung commit (không để repository im 3 tuần liên tiếp).
