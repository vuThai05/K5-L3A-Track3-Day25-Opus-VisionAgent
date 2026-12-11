# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** TODO (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** TODO (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** TODO

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Trần Tuấn Đăng | 2A202603618 | Infra & Sweep Lead | Host Qwen3-VL-4B trên Colab T4 + ngrok cho cả nhóm; viết `find_sweet_spot`; chạy token-budget sweep 4 mức (`token_sweep.csv`) và viết mục 3 của report |
| 2 | TODO | TODO | Data & Probe Lead | TODO |
| 3 | TODO | TODO | Core Pipeline Lead | TODO |
| 4 | TODO | TODO | Stress Test & QA Lead | TODO |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## HoVaTen-MSSV

- Vai trò:
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## TranTuanDang-2A202603618

- **Vai trò:** Infra & Sweep Lead.
- **Phần đã làm (file / commit):**
  - Host `Qwen/Qwen3-VL-4B-Instruct` (4-bit NF4) trên Colab T4 bằng `src/Colab_Host_Qwen3_VL_4B_T4.ipynb`, mở endpoint
    OpenAI-compatible qua ngrok (authtoken để trong Colab Secrets, không đưa vào repo), chia sẻ `VLM_BASE_URL` và
    `VLM_API_KEY` cho nhóm và giữ endpoint sống trong suốt buổi lab.
  - `src/lab25/sweep.py` — hàm `find_sweet_spot`, xử lý cả `box_survived` dạng chuỗi khi đọc lại từ CSV (commit `b838638`).
  - Chạy Bước 4 trên `sweep_damage` ở 4 mức `max_pixels` (100352, 200704, 401408, 802816), ghi `submission/token_sweep.csv`
    và 4 trace sweep vào `raw_traces.jsonl` (commit `3a20e56`); viết mục 3 (Token-Budget Sweep) của `report.md`.
- **Điều đã hiểu được:**
  - `max_pixels` quyết định số visual token: ảnh được resize theo bội số 32 px (patch 16 × merge 2), nên token tăng gần
    tuyến tính theo pixel (96 → 748), trong khi bộ nhớ chỉ tăng ~190 MB vì phần lớn VRAM là trọng số model.
  - Nhiều pixel hơn không đồng nghĩa box chính xác hơn: ở ảnh sweep, model khoanh cả cái thùng ở 3/4 mức và chỉ định vị
    đúng góc rách ở 401408 (IoU 0.29), nên không có sweet spot. Đây là lỗi grounding chứ không phải lỗi độ phân giải.
  - Hash chain trong `raw_traces.jsonl` chống sửa box/trace bằng tay: mỗi trace chứa hash của trace trước, nên chỉ một máy
    được ghi file tại một thời điểm.
- **Khó khăn và cách xử lý:**
  - Lần chạy sweep đầu trùng thời điểm với lần chạy `main` của Core Pipeline Lead, cả hai cùng nối tiếp từ trace probe nên
    chuỗi hash bị rẽ nhánh. Không sửa tay trace: bỏ bản sweep cục bộ, pull bản `main` của nhóm rồi chạy lại sweep nối
    tiếp phía sau, kiểm tra lại toàn chuỗi hợp lệ trước khi push. Sau đó nhóm thống nhất báo trước trong nhóm chat khi gọi model.
  - Sweet spot ra `None`: kiểm tra overlay để chắc gold box đúng vùng hư hại, rồi báo cáo trung thực thay vì nới gold box
    cho khớp model.
