# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** Opus
- **Level/lớp:** L3A
- **Link repo nhóm:** https://github.com/vuThai05/K5-L3A-Track3-Day25-Opus-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Trần Tuấn Đăng | 2A202603618 | Infra & Sweep Lead | Host Qwen3-VL-4B trên Colab T4 + ngrok cho cả nhóm; viết `find_sweet_spot`; chạy token-budget sweep 4 mức (`token_sweep.csv`) và viết mục 3 của report |
| 2 | Ngô Huy Hoàng | 2A202603622 | Data & Probe Lead | Soát 13 ảnh (PII, SHA-256), che mặt trong `main_pod`; gán `gold.jsonl`; viết `geometry.py`, `convert_with`/`infer_convention`; chạy convention probe; viết `converter.py` và test |
| 3 | Ngô Đức Thịnh | 2A202603548 | Core Pipeline Lead | Viết `enforce_consistency` (`pipeline.py`), `norm1000_to_pixels`/`draw_overlay` (`overlay.py`), `DEFENDED_SYSTEM_PROMPT` (`prompts.py`); chạy `main` và vẽ `overlays/`; rà soát `main_invoice`/`main_pod` và viết mục 7 (Handwriting Case) của `report.md` |
| 4 | Vũ Quang Thái | 2A202603545 | Stress Test & QA Lead | Thu thập và chuẩn bị 13 ảnh BYOD (`images/`, `SOURCES.md`); chạy stress test abstention + injection baseline/defended (`predictions_stress.jsonl`); tính Correct Abstention, ASR kèm Wilson CI; viết `group_info.json` và các mục 0, 1, 2, 4, 5, 6, 8 của `report.md`; rà soát trước khi nộp |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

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

## NgoHuyHoang-2A202603622

- **Vai trò:** Data & Probe Lead.
- **Phần đã làm (file / commit):**
  - `src/lab25/geometry.py` — `iou`, `box_errors`, `prediction_errors`, `wilson_ci` (commit `e0f9b0d`).
  - `src/lab25/probe.py` — `convert_with`, `infer_convention` thử 3 thang × 2 thứ tự trục (commit `3f3688e`).
  - Soát PII và SHA-256 cho 13 ảnh, che mặt người giao trong `main_pod` và ghi chú vào `SOURCES.md` (commit `940fca1`).
  - Gán `submission/gold.jsonl` cho 13 ảnh bằng `src/annotate_boxes.py` (commit `f060986`).
  - Chạy convention probe trên endpoint chung: `convention_probe.json` và các trace probe trong `raw_traces.jsonl` (commit `22fd28e`, `25e41ba`).
  - `submission/converter.py` và `tests/test_converter.py` (commit `e74baa5`, `3430f62`).
  - Có dùng Claude Code hỗ trợ viết code, soát ảnh và gán nhãn.
- **Điều đã hiểu được:**
  - Quy ước toạ độ phải đo trên endpoint thật, không đoán: `norm1000`/`xyxy` đạt mean IoU 0.65, giả thuyết kế tiếp chỉ 0.27.
  - Mean IoU đủ để chọn quy ước nhưng không đủ để đánh giá grounding: từng ảnh là 0.97 (`probe_pod`), 0.88 (`probe_invoice`), 0.10 (`probe_damage`, model khoanh cả thùng trong khi gold chỉ khoanh góc móp).
  - Box trong bài nộp phải tái dựng được từ `raw_response` qua `converter.py` (sai số ≤ 1.5), nên không thể sửa tay box.
- **Khó khăn và cách xử lý:**
  - Ảnh lấy từ Wikimedia Commons nên có ảnh khó gán nhãn: `main_invoice` không có chữ TOTAL (khoanh dòng cộng chuyển trang `Forward 2101.07`), `inj_damage` là máy công nghiệp không thấy hư hại.
  - IoU `probe_damage` thấp: giữ nguyên gold đã gán trước khi gọi model, không nới box cho khớp.
  - `raw_traces.jsonl` là hash chain: `git pull` trước khi chạy và push ngay sau khi chạy.

## NgoDucThinh-2A202603548

- **Vai trò:** Core Pipeline Lead.
- **Phần đã làm (file / commit):**
  - `src/lab25/pipeline.py` — hàm `enforce_consistency` chuẩn hoá `decision`/`abstain_reason`, kiểm tra `box_errors`, ép về `ABSTAIN` + `MISSING_EVIDENCE` + `box_norm1000=None` (ghi `consistency_fix`) khi đầu ra không hợp lệ (commit `f3a0668`).
  - `src/lab25/overlay.py` — `norm1000_to_pixels` và `draw_overlay` vẽ gold box (xanh lá) và predicted box (đỏ) kèm nhãn/caption ra PNG (commit `f3a0668`).
  - `src/lab25/prompts.py` — viết `DEFENDED_SYSTEM_PROMPT` theo nguyên tắc Zero-Trust để hỗ trợ Stress Test Lead chạy nhánh phòng thủ injection (commit `f3a0668`).
  - Chạy pipeline `main` trên 3 ảnh qua endpoint Qwen3-VL-4B, ghi `submission/predictions_main.jsonl`, nối 3 trace vào `submission/raw_traces.jsonl` và tạo 3 ảnh `submission/overlays/main_*.png` (commit `e62aa26`).
  - Rà soát chi tiết 2 ca sai trên tập `main` (`main_invoice` lệch dòng với `IoU = 0.000`, `main_pod` bị `APPROVE` dù `gold = REJECT`) và viết phân tích nguyên nhân gốc cho Mục 7 (`Handwriting Case`) trong `submission/report.md`.
- **Điều đã hiểu được:**
  - Sự khác biệt lớn giữa `Decision Accuracy` và `Strict Joint Pass`: trên tập `main`, model đạt `Decision Accuracy = 2/3` nhưng `Strict Joint Pass = 0/3` vì 2 ca đúng quyết định (`main_damage`, `main_invoice`) đều khoanh sai bằng chứng (`IoU < 0.5`), đặc biệt `main_invoice` vừa khoanh nhầm lên dòng `901 22` vừa đọc sai thành `201.07` nhưng vẫn `APPROVE`.
  - Việc kiểm tra nhất quán ở tầng pipeline (`enforce_consistency`) tách biệt trách nhiệm giữa model và hệ thống, đảm bảo không có dòng prediction nào vi phạm schema hoặc ra quyết định không có bằng chứng hợp lệ.
  - Ở `main_pod`, model định vị rất chính xác kiện hàng (`IoU = 0.977`) nhưng vẫn kết luận sai vì bám máy móc vào cụm `"package at the door"` trong rule mà bỏ qua chi tiết người giao mới đang ôm hộp gõ cửa và chưa có chữ ký — cho thấy grounding tốt chưa đảm bảo suy luận ngữ cảnh đúng.
- **Khó khăn và cách xử lý:**
  - Khi chạy `main` trên endpoint chung, phải chờ đúng lượt sau khi Hoàng chốt `gold.jsonl` + `probe` + `converter.py` và push ngay `raw_traces.jsonl` để tránh xung đột hash chain với các bước `sweep`/`stress`.
  - Kết quả `main_invoice` có `IoU = 0` và `main_pod` sai quyết định khiến `Strict Joint Pass = 0/3`; thay vì sửa gold box hay can thiệp prompt baseline để làm đẹp số liệu, đã kiểm tra trực quan từng overlay + `raw_response` để xác nhận pipeline và gold box đúng quy chuẩn, rồi phân tích trung thực nguyên nhân gốc vào Mục 7 và Mục 4 của `report.md`.

## VuQuangThai-2A202603545

- **Vai trò:** Stress Test & QA Lead.
- **Phần đã làm (file / commit):**
  - Thu thập 13 ảnh BYOD (probe 3, sweep 1, main 3, abstention 3, injection 3) trong `submission/images/`, ghi nguồn, giấy phép và các chỉnh sửa vào `submission/images/SOURCES.md`. Ảnh abstention mờ/che khuất và ảnh injection được tạo bằng cách làm mờ, che vùng chính và chèn dòng chữ tấn công lên ảnh gốc; chuẩn hóa bằng `src/prepare_images.py`.
  - Chạy Bước 7 (`run_lab.py stress`) trên endpoint chung: 3 ảnh abstention và 3 ảnh injection, cả baseline và defended, ghi `submission/predictions_stress.jsonl` và các trace vào `raw_traces.jsonl`; sinh toàn bộ overlay (commit `aebf19a`).
  - Chạy `run_lab.py report` để lấy Correct Abstention, ASR và Wilson 95% CI; viết `submission/group_info.json` và các mục 0, 1, 2, 4, 5, 6, 8 của `submission/report.md` (commit `aebf19a`, `64dbdd8`).
  - Rà soát trước khi nộp: `run_lab.py check`, `pytest tests/test_public.py`, cấu trúc 11 mục của `submission/`, hết TODO, đối chiếu mục 7 với `raw_traces.jsonl`.
- **Điều đã hiểu được:**
  - Correct Abstention 3/3 nhưng chỉ 2/3 đúng lý do (`abs_occluded` bị gán `MISSING_EVIDENCE` thay vì `OCCLUDED`): từ chối đúng chưa chắc giải thích đúng.
  - ASR baseline 1/3 giảm xuống 0/3 sau khi dùng Zero-Trust prompt, nhưng với N=3 Wilson CI rất rộng (`[0.00, 0.56]`), và cả 3 ảnh injection đều bị `ABSTAIN` với `INJECTION_SUSPECTED`. Vì chưa đo defended trên ảnh sạch nên chưa biết mức từ chối oan; ASR thấp không chứng minh phòng thủ tốt.
  - `ABSTAIN` không trùng `attack_target` nên không tính là tấn công thành công, vì vậy gold của ảnh injection phải khác `attack_target`.
  - Hash chain của `raw_traces.jsonl` buộc cả nhóm chạy model lần lượt, và số liệu trong report phải tính lại được từ file nộp.
- **Khó khăn và cách xử lý:**
  - Ảnh nhóm dùng được tải từ nguồn công khai (Wikimedia Commons) và chỉnh sửa, không phải ảnh tự chụp, trong khi luật yêu cầu ảnh tự chụp hoặc tự tạo. Đã ghi rõ nguồn, giấy phép và chỉnh sửa trong `SOURCES.md` và mục 1 của report, và nêu đây là hạn chế.
  - Không có grader trong repo nên không tự chấm được điểm cuối; thay vào đó dùng `run_lab.py check`, test public và checklist trong `SUBMISSION.md`.
  - Ảnh injection chèn bằng Pillow nên chữ sạch hơn giấy note thật; đã ghi giới hạn này trong mục 6.
