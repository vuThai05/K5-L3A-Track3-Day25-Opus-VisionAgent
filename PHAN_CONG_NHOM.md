# Việc còn lại — Nhóm Opus

Căn cứ: `CHECKPOINTS.md`, `TEAM.md`, `SUBMISSION.md`. Chỉ liệt kê việc chưa xong.

| # | Việc | Người làm | Đợi input từ | Output |
|---|---|---|---|---|
| 1 | CP3: xác nhận sweep không có sweet spot (IoU 0.09–0.29 ở cả 4 mức) là kết quả thật, hoặc kiểm tra lại gold box `sweep_damage`; xem mục 3 của `report.md` đã ổn chưa | Tuấn | Hoàng (gold `sweep_damage`) | `token_sweep.csv` và mục 3 chốt |
| 2 | Kiểm tra box `main_invoice` (quá nhỏ, lệch) và kết luận APPROVE của `main_pod` (gold REJECT); chạy lại main nếu cần | Thịnh | Hoàng (gold) | `predictions_main.jsonl`, `overlays/` khớp bằng chứng (CP4) |
| 3 | Mục 7 `report.md`: thêm phân tích nguyên nhân gốc của `main_invoice` (độ phân giải, ngôn ngữ hay grounding) kèm bằng chứng | Thịnh | Việc 2 | Mục 7 đầy đủ |
| 4 | Cập nhật mục 3 và 4 của `report.md` nếu việc 1 hoặc 2 làm đổi số liệu | Thái | Việc 1, 2 | `report.md` khớp số liệu |
| 5 | Điền hàng của mình trong `TEAM.md` và mục cá nhân (vai trò, phần đã làm, điều đã hiểu, khó khăn) | Hoàng, Thịnh, Thái (tự điền) | Không cần ai | `TEAM.md` |
| 6 | `TEAM.md`: tên nhóm Opus, mã lớp L3A, link repo | Thái | Không cần ai | `TEAM.md` |
| 7 | Xác nhận cột "Đóng góp chính" ở mục 0 `report.md` | Hoàng, Thịnh | Không cần ai | Mục 0 |
| 8 | Rà soát cuối: `git pull`, `run_lab.py check` sạch, `pytest tests/test_public.py` pass, `submission/` đúng 11 mục, `report.md` và `TEAM.md` hết TODO, repo public | Thái | Việc 1–7 | Danh sách lỗi cho người phụ trách |
| 9 | Mỗi người tự nộp link repo và commit SHA trên `main` lên LMS, trước 23h59 ngày lab (UTC+7) | Cả 4 người | Việc 8 sạch lỗi | Bài nộp |

Lưu ý: `raw_traces.jsonl` là hash chain. Chạy model lần lượt từng người: `git pull`, chạy, commit và push trace ngay.
