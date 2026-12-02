# Non-preemptive Priority Scheduling — Tài liệu module

**Phạm vi:** Module `NonPreemptiveScheduler` trong dự án PriorityScheduling.
**Pseudocode và flowchart:** [algorithms.md](algorithms.md).
**Trạng thái:** Đã triển khai và kiểm thử (unit test N01–N18, regression test NP).
**Căn cứ:** `docs/conventions.md` (quy ước chung của nhóm).

## 1. Cấu trúc thư mục

```text
PriorityScheduling/
├── src/
│   └── core/
│       ├── Process.h
│       ├── GanttSegment.h
│       ├── ScheduleResult.h
│       ├── NonPreemptiveScheduler.h
│       ├── NonPreemptiveScheduler.cpp
│       ├── Metrics.h
│       └── Metrics.cpp
├── tests/
│   └── unit/                 # Test độc lập từng module
├── samples/
│   └── sample.csv            # Bộ dữ liệu mẫu dùng chung
├── output/                   # Kết quả xuất CSV
└── docs/
    ├── conventions.md
    └── NonPreemptive.md
```
## 2. Kiểu dữ liệu dùng chung
| Kiểu | Trường | Vai trò |
|---|---|---|
| `Process` | `int pid`, `long long arrivalTime`, `long long burstTime`, `int priority` | Dữ liệu tiến trình đầu vào |
| `GanttSegment` | `int pid`, `long long startTime`, `long long endTime` | Một khoảng thời gian CPU chạy tiến trình hoặc IDLE |
| `ProcessResult` | `int pid`, `long long completionTime`, `long long turnaroundTime`, `long long waitingTime`, `long long responseTime` | Kết quả của từng tiến trình |
| `ScheduleResult` | `processes`, `gantt`, `averageWaitingTime`, `averageTurnaroundTime`, `averageResponseTime` | Kết quả lập lịch tổng hợp |

- `pid > 0` và không trùng; `arrivalTime >= 0`; `burstTime > 0`.
- `pid = -1` trong `GanttSegment` biểu thị **IDLE**.
- Thứ tự nhập được giữ bằng **vị trí phần tử trong `std::vector<Process>`**, **không có trường `inputOrder`**.
- Các thời gian dùng `long long`; các giá trị trung bình dùng `double`.

## 3. Quy tắc lập lịch Non-preemptive

**Non-preemptive** nghĩa là khi CPU đã chọn một tiến trình, nó chạy liên tục **hết `burstTime`**, không bị tiến trình mới đến ngắt.

Ở mỗi lần CPU rảnh, chỉ xét các tiến trình đã đến (`arrivalTime <= thời điểm hiện tại`) và chưa chạy xong. Chọn theo thứ tự:

1. `priority` **nhỏ hơn** được ưu tiên hơn.
2. Nếu cùng `priority`, chọn `arrivalTime` **nhỏ hơn**.
3. Nếu vẫn hòa, chọn tiến trình xuất hiện **trước trong vector đầu vào** (thứ tự dòng CSV).
4. Nếu chưa có tiến trình sẵn sàng, ghi đoạn **IDLE** đến thời điểm đến gần nhất.

Mô hình **không có I/O, không tính chi phí chuyển ngữ cảnh**. *Starvation/aging nằm ngoài phạm vi, không cài đặt* theo quy ước nhóm.

**Luồng xử lý:**

```text
Nhận vector<Process>
        |
        v
Thời gian hiện tại = 0; chưa tiến trình nào hoàn thành
        |
        v
Còn tiến trình chưa xử lý? -- Không --> Trả ScheduleResult
        |
       Có
        v
Có tiến trình đã đến? -- Không --> Ghi IDLE; nhảy đến AT gần nhất --+
        |                                                            |
       Có                                                            |
        v                                                            |
Chọn theo priority → arrivalTime → vị trí trong vector               |
        |                                                            |
        v                                                            |
Chạy hết burstTime (không ngắt)                                      |
        |                                                            |
        v                                                            |
Lưu ProcessResult và GanttSegment; cập nhật thời gian ----------------+
```

## 4. Giao diện scheduler (API)
Scheduler có **một class và một hàm public duy nhất**:

```cpp
// src/core/NonPreemptiveScheduler.h
class NonPreemptiveScheduler {
public:
    static ScheduleResult schedule(const std::vector<Process>& processes);
};
```

**Cách gọi (minh họa cách sử dụng API, không phải code đã triển khai):**

```cpp
std::vector<Process> processes = {
    {1, 0, 5, 3},
    {2, 1, 3, 1},
    {3, 2, 2, 2},
    {4, 4, 4, 1}
};
ScheduleResult result = NonPreemptiveScheduler::schedule(processes);
```

Hàm chỉ nhận `vector<Process>` và trả `ScheduleResult`: **không đọc/ghi CSV, không phụ thuộc Qt, không vẽ giao diện**.

## 5. File CSV đầu vào

CSV do `CsvHandler` đọc, sau đó truyền danh sách `Process` cho scheduler. Header chuẩn:

```csv
pid,arrival,burst,priority
```

- `pid`: số nguyên dương, duy nhất.
- `arrival`: số nguyên không âm; `burst`: số nguyên dương; `priority`: số nguyên.
- Giữ nguyên thứ tự dòng CSV khi tạo vector để xử lý hòa.
- `CsvHandler` chịu trách nhiệm kiểm tra dữ liệu, xử lý lỗi và báo lỗi tiếng Việt kèm số dòng. Scheduler **không** xử lý việc đọc CSV.

## 6. Phân vai tính toán và kết quả

**`NonPreemptiveScheduler` phụ trách:** chọn tiến trình, xác định thứ tự chạy, tạo `gantt` và `ProcessResult` cho từng tiến trình.

Các công thức của mỗi tiến trình:

| Ký hiệu | Ý nghĩa | Công thức |
|---|---|---|
| `AT` | Thời điểm đến | `arrivalTime` |
| `BT` | Thời gian xử lý | `burstTime` |
| `ST` | Lần đầu được chạy | Dùng để tính RT, không là trường của `ProcessResult` |
| `CT` | Thời điểm hoàn thành | Thời điểm kết thúc chạy |
| `TAT` | Thời gian quay vòng | `CT - AT` |
| `WT` | Thời gian chờ | `TAT - BT` |
| `RT` | Thời gian phản hồi | `ST - AT` |

Trong mô hình không ngắt, không có I/O: **WT = RT**.

**`Metrics` phụ trách:** tính ba trung bình `averageWaitingTime`, `averageTurnaroundTime`, `averageResponseTime` và số liệu so sánh hai thuật toán. Scheduler không tự triển khai lại các phép tính trung bình.

**Ví dụ minh họa thuật toán** (bộ dữ liệu giải thích, **không khẳng định là nội dung `samples/sample.csv`**):

| PID | AT | BT | Priority |
|---:|---:|---:|---:|
| 1 | 0 | 5 | 3 |
| 2 | 1 | 3 | 1 |
| 3 | 2 | 2 | 2 |
| 4 | 4 | 4 | 1 |

Tại `t = 0` chỉ có P1, nên P1 chạy hết từ 0 đến 5. Đến `t = 5`, P2 và P4 cùng priority 1, P2 đến trước nên chạy trước. Sau đó là P4 và P3.

```text
0       5       8        12    14
|  P1   |  P2   |   P4   | P3 |
```

| PID | CT | TAT | WT | RT |
|---:|---:|---:|---:|---:|
| 1 | 5 | 5 | 0 | 0 |
| 2 | 8 | 7 | 4 | 4 |
| 3 | 14 | 12 | 10 | 10 |
| 4 | 12 | 8 | 4 | 4 |

Kết quả trung bình từ các dòng trên (do `Metrics` tính): **WT = 4,50**, **TAT = 8,00**, **RT = 4,50**.

## 7. File CSV đầu ra

`CsvHandler` xuất dữ liệu nhận được, **không tính toán lại**. Các file liên quan tới Non-preemptive:

| File | Nội dung |
|---|---|
| `output/np_result.csv` | Kết quả từng tiến trình |
| `output/np_gantt.csv` | Các đoạn Gantt |
| `output/comparison.csv` | So sánh trung bình NP và P (do phần tích hợp cung cấp) |

Định dạng kết quả:

```csv
pid,CT,TAT,WT,RT
```

Định dạng Gantt:

```csv
pid,start,end
```

Ghi `pid = -1` cho IDLE. Các đoạn Gantt liền kề cùng `pid` cần được gộp trước khi ghi hoặc hiển thị. File so sánh có header `metric,np,p`, một dòng cho mỗi trung bình và hiển thị hai chữ số thập phân.

## 8. Kiểm thử module

Sau khi hoàn thành code, mình sẽ kiểm tra lại module Non-preemptive để đảm bảo thuật toán chạy đúng theo yêu cầu.

Một số trường hợp cần kiểm tra:

- Kiểm tra khi chỉ có một tiến trình.
- Kiểm tra tiến trình đang chạy có bị ngắt khi tiến trình ưu tiên cao hơn xuất hiện hay không.
- Kiểm tra thứ tự chạy khi các tiến trình có cùng độ ưu tiên.
- Kiểm tra trạng thái IDLE khi CPU chưa có tiến trình để chạy.
- Kiểm tra kết quả tính toán CT, TAT, WT, RT và Gantt Chart có chính xác không.

Phần kiểm thử sẽ sử dụng **doctest** theo quy định chung của nhóm và được thực hiện sau khi viết xong thuật toán.

## 9. Giao diện hiển thị (UI)

Module không tự vẽ UI. Phần `ui/` sẽ nhận `ScheduleResult` để:

- Hiển thị PID số nguyên `1` thành `P1`; `-1` thành `IDLE`.
- Hiển thị bảng `CT/TAT/WT/RT`, các giá trị trung bình và Gantt Chart.
- Cho phép người dùng chạy thuật toán và xuất kết quả bằng phần chức năng tích hợp.

## 10. Benchmark hiệu năng

Dữ liệu benchmark được sinh vào `input/perf_*.csv`, tên file chứa số tiến trình.
Các file này không có sẵn trong Git; phải sinh trước khi đo. Không sử dụng các
tên `perf_small.csv`, `perf_medium.csv`, `perf_large.csv`.

| File | Số tiến trình |
|---|---:|
| `input/sample.csv` | 10 |
| `input/sample_20.csv` | 20 |
| `input/perf_1000000.csv` | 1.000.000 |
| `input/perf_2000000.csv` | 2.000.000 |

Chạy từ thư mục gốc repository, dùng bản **Release**. Ví dụ với MSYS2 UCRT64
trên Windows (terminal đã có CMake, Ninja và compiler trong PATH):

```powershell
cmake -S . -B build-release -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=C:/msys64/ucrt64/bin/g++.exe -DCMAKE_PREFIX_PATH=C:/msys64/ucrt64
cmake --build build-release
./build-release/generate_perf.exe --out input --seed 42 --sizes 1000000 2000000
./build-release/benchmark_np.exe input/perf_1000000.csv 5
./build-release/benchmark_np.exe input/perf_2000000.csv 5
ctest --test-dir build-release --output-on-failure
```

Linux dùng cùng target CMake, bỏ các tham số đường dẫn Windows và đuôi `.exe`.

`benchmark_np` đọc CSV một lần rồi đo tối thiểu 3 lần (mặc định 5). Đồng hồ
`steady_clock` chỉ bao quanh `NonPreemptiveScheduler::schedule`, bao gồm cấp phát
kết quả; không tính đọc CSV, Metrics, checksum, xuất kết quả hoặc hủy kết quả.
CSV ra stdout ghi từng lần đo; stderr ghi trung bình, trung vị và peak RSS.
Checksum bao phủ toàn bộ `processes` và `gantt`, dùng để đối chiếu trước/sau tối ưu.
Peak RSS là đỉnh bộ nhớ **toàn tiến trình**, có cả đọc CSV, không phải bộ nhớ riêng
của scheduler. Đơn vị MiB = 1.048.576 byte; không so trực tiếp với số MB chưa rõ
phương pháp đo.

Mục tiêu: NP 1M < 400 ms, 2M < 1.000 ms. Đo lại trên i5-11400F (Ubuntu, GCC 13.3,
Release, 5 lượt): 100k = 13,7 ms, 1M = 242 ms, 2M = 577 ms — đạt cả hai mục tiêu.
Số từng lượt trên máy Windows của người làm nằm trong
[báo cáo tối ưu NP](../report/non-preemptive-optimization.md).
Cần đo lại trên máy nghiệm thu với cùng compiler, Release và dữ liệu; không dùng
thời gian Debug để so sánh. `Metrics::fillAverages` vẫn được nơi gọi thực hiện sau
scheduler. Báo cáo đặt ở `report/`, không trộn với CSV kết quả ở `output/`.

---

**Tóm tắt trách nhiệm:** Người làm Non-preemptive tập trung vào `NonPreemptiveScheduler` (xếp lịch, `ProcessResult`, `gantt`) và test độc lập. Đọc CSV, tính trung bình, vẽ UI, xuất file và benchmark thuộc các module được phân công riêng.
