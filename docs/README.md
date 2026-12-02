# Tài liệu dự án — Priority Scheduling (OS_SCH_03)

Đề tài: **OS_SCH_03 — Priority scheduling: non-preemptive và preemptive**.
Đây là mục lục tài liệu của repo; README ở thư mục gốc dành cho cài đặt và chạy nhanh.

## 1. Thứ tự đọc đề xuất

1. [`../README.md`](../README.md) — giới thiệu, cài đặt, build, chạy, demo.
2. [`conventions.md`](conventions.md) — quy ước chung của nhóm.
3. [`api.md`](api.md) — hợp đồng API đã chốt (FROZEN) và bảng kết quả chuẩn.
4. [`algorithms.md`](algorithms.md) — pseudocode, flowchart, độ phức tạp.
5. Tài liệu module: [`csv-handler.md`](csv-handler.md), [`NonPreemptive.md`](NonPreemptive.md),
   [`Preemptive.md`](Preemptive.md), [`GUI.md`](GUI.md).
6. [`testing.md`](testing.md) và [`test-cases/`](test-cases/) — chiến lược kiểm thử và đặc tả test.
7. [`benchmark.md`](benchmark.md) — phương pháp đo và kết quả hiệu năng.
8. [`../report/report.md`](../report/report.md) hoặc
   [`../report/full_project_report.md`](../report/full_project_report.md) — báo cáo cuối.
9. [`interactive_priority_scheduling.html`](interactive_priority_scheduling.html) — giải thích trực quan.

## 2. Danh mục tài liệu

| Nhóm | File | Nội dung | Dành cho |
|---|---|---|---|
| Bắt đầu | [`../README.md`](../README.md) | Giới thiệu, cài đặt, build, chạy, demo, cấu trúc repo | Mọi người |
| Quy ước | [`conventions.md`](conventions.md) | Cấu trúc thư mục, kiểu dữ liệu, quy tắc lập lịch, quy ước code/test | Thành viên, người chấm |
| API | [`api.md`](api.md) | Hợp đồng API v1.0, bất biến, bảng kết quả chuẩn | Lập trình viên |
| Thuật toán | [`algorithms.md`](algorithms.md) | Pseudocode, flowchart, độ phức tạp của NP và P | Người đọc thuật toán |
| Module CSV | [`csv-handler.md`](csv-handler.md) | Đọc/ghi CSV, validate, thông báo lỗi | Thành viên CSV |
| Module NP | [`NonPreemptive.md`](NonPreemptive.md) | Thiết kế, luồng xử lý, benchmark Non-preemptive | Thành viên NP |
| Module P | [`Preemptive.md`](Preemptive.md) | Thiết kế, luồng xử lý, tối ưu event-based | Thành viên P |
| Module GUI | [`GUI.md`](GUI.md) | MainWindow, Gantt, virtual table, luồng thao tác | Thành viên GUI |
| Kiểm thử | [`testing.md`](testing.md) | Tổng quan 3 bộ test, cách chạy, map test ID → file | Người chấm, QA |
| Test case | [`test-cases/README.md`](test-cases/README.md) | Đặc tả C01–C25, N01–N18, P01–P18, U01–U16, M01–M07, I01–I08 | Thành viên, QA |
| Hiệu năng | [`benchmark.md`](benchmark.md) | Môi trường đo, dataset, kết quả NP/P/GUI, cách tái lập | Người chấm, QA |
| Báo cáo | [`../report/report.md`](../report/report.md) / [`report.pdf`](../report/report.pdf) | Báo cáo cuối bản tiếng Anh | Giảng viên |
| Báo cáo | [`../report/full_project_report.md`](../report/full_project_report.md) / [`full_project_report.pdf`](../report/full_project_report.pdf) / [`full_project_report.docx`](../report/full_project_report.docx) | Báo cáo cuối bản tiếng Việt (Markdown, PDF, Word) | Giảng viên |
| Tối ưu NP | [`../report/non-preemptive-optimization.md`](../report/non-preemptive-optimization.md) | Số liệu benchmark trước/sau tối ưu NP | Người chấm, QA |
| Trực quan | [`interactive_priority_scheduling.html`](interactive_priority_scheduling.html) | Trang HTML offline mô phỏng hai thuật toán | Mọi người |

## 3. Quy ước cập nhật tài liệu

- Dùng Markdown, liên kết tương đối trong repo.
- Tài liệu mô tả hành vi phải khớp `docs/api.md` và `docs/conventions.md`; nếu code khác
  đặc tả thì code sai, không phải sửa đặc tả cho khớp code.
- Khi số test hoặc số benchmark thay đổi, cập nhật đồng thời:
  `docs/testing.md`, `docs/benchmark.md`, `README.md` và báo cáo cuối.
- Không đưa file build, dữ liệu `perf_*.csv` hoặc kết quả tạm vào `docs/`.
