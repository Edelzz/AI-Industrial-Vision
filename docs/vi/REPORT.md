# Báo cáo dự án

Tiếng Việt · [English](../en/REPORT.md)

## Day 00 — Thiết lập môi trường

**2026-12-31 · PASS** cho môi trường Python. Chạy từ thư mục gốc trên Linux.

| Lệnh | Kết quả quan sát |
| --- | --- |
| `.venv/bin/python scripts/check_env.py` | Mã thoát 0, Python 3.12.3, trống 165,2 GiB |
| `/usr/bin/python3 scripts/check_env.py` | Mã thoát 1 đúng dự kiến khi chạy ngoài môi trường ảo |
| `.venv/bin/python -m pip check` | Không phát hiện xung đột |

Kết quả được ghi từ terminal, chưa lưu log gốc. Phiên kiểm tra không thấy
thiết bị video. Day 01 cần mở webcam thật và kiểm tra OpenCV.

## Day 01 — Industrial Machine Vision & Image Acquisition · 2026-12-31

**Day 01 · PASS** — Đã xác minh 10 ảnh webcam 1280 × 720, mỗi nhóm có một QR Code và một Data Matrix.

- Mục tiêu — Thu ảnh có kiểm soát và lưu metadata.
- File thay đổi — `configs/camera.toml`, `scripts/capture.py`, `src/vision/acquisition.py`, `tests/test_capture.py`, `requirements.txt`, `.gitignore`, README, REPORT, PROGRESS.
- Ubuntu 24.04.5 LTS, i5-1240P, 12 cores / 16 threads, 15 GiB RAM, 165.0 GiB free, Git 2.43.0, Python 3.12.3, pip 24.0, OpenCV 4.14.0.94, NumPy 2.6.0.

### Lệnh kiểm tra đã chạy

```bash
source .venv/bin/activate
python scripts/check_env.py
python -m pip check
python -m unittest discover -s tests -v
python -m scripts.capture --camera 99 --probe
python -m scripts.capture --probe
python -m scripts.capture --verify
```

### Kết quả và bằng chứng cục bộ

- [Camera log](../../results/day01/camera.log) — Phiên 15:14:35 ghi 25 mẫu tốc độ vòng lặp ở 1280 × 720 (24 mẫu 10,0 FPS và 1 mẫu 10,1 FPS). Cuối phiên, Qt báo lỗi `NULL guiReceiver` khi kiểm tra trạng thái cửa sổ. Cần kiểm tra lại thao tác đóng cửa sổ.

- REAL · `logs/day01.log` — Phiên kiểm tra tự động `a02d8bd6d20744b39e0ceb5b70144420`, camera 0. Độ phân giải yêu cầu và thực nhận đều là 1280 × 720. Driver báo 10,00 FPS, vòng đọc đo được 10,0 FPS. Chế độ `--probe` không mở preview hay lưu ảnh.
- Kiểm tra lỗi · Camera 99 không mở được như dự kiến. Lỗi này thuộc lần thử riêng.
- SYNTHETIC · `logs/day01-tests.log` — 8/8 kiểm thử đạt sau khi sửa đường dẫn log. Đã ghi và đọc lại PNG, CSV tạm. Cửa sổ ảnh đen mở được dù Qt cảnh báo thiếu plugin Wayland.
- `logs/day01-environment.log` — Sandbox không thấy camera. Ubuntu bên ngoài thấy video0 và video1. Không có xung đột thư viện.
- Đã xóa 4 ảnh phiên trước và 2 ảnh lặp trong phiên mới, cập nhật manifest. `python -m scripts.capture --verify` PASS. [Webcam CSV](../../results/day01/webcam.csv) · 10/10 `PROD:A01:0001`. Chưa xác minh phần trăm sáng màn hình, khoảng cách theo cm và FOV.
- CSV ghi mức xám trung bình và phương sai Laplacian trong vùng mã. Đây là mẫu đã chọn, không dùng để ước lượng tỷ lệ đọc chung.
- Cần giải thích — Vì sao FOV thay đổi khi độ phân giải giữ nguyên? Khi nào phơi sáng dài gây nhòe? Vì sao FPS preview khác driver?
- Còn theo dõi lỗi Qt khi đóng cửa sổ.


SYNTHETIC · 10 cặp QR Code và Data Matrix. Đọc lại đúng nội dung và định dạng 20/20 PNG và 20/20 nhãn trên PDF kết xuất ở 150 dpi. Chưa kiểm tra bản in. [CSV](../../results/day01/labels/manifest.csv) · `python -m scripts.generate_labels`

## Day 02 — QR Code & Data Matrix Recognition · 2026-12-31

> **Day 02 · PASS** — Method A đọc đúng 20/20 ảnh sạch, 10/10 ảnh webcam đã chọn và cả hai nhãn trực tiếp.

Mục tiêu — Đo Method A độc lập với kiểm tra SKU.

File thay đổi — `scripts/capture.py`, `scripts/day02_samples.py`,
`scripts/decode.py`, `scripts/benchmark_a.py`, `src/vision/decoder.py`,
`src/vision/validation.py`, `tests/test_method_a.py`, requirements, README, REPORT, PROGRESS.

### Lệnh đã chạy

```bash
source .venv/bin/activate
python -m scripts.capture --verify
python -m pip check
python -m scripts.day02_samples
python -m scripts.decode --webcam --check-pair --seconds 90
python -m scripts.decode --webcam --camera 99 --seconds 1
python -m scripts.decode --image results/day02/samples/QR-01.png --output results/day02/preview.png
python -m scripts.benchmark_a --replay --out results/day02/baseline
python -m unittest discover -s tests -v
```

### Kết quả đo

| Nhóm | n | Read success | Accuracy | Wrong decode | Mean decode (ms) | Mean total (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SYNTHETIC · clean | 20 | 100% | 100% | 0% | 2.218 | 2.280 |
| REAL · replay | 10 | 100% | 100% | 0% | 5.156 | 5.207 |

[CSV](../../results/day02/baseline/method_a.csv) · [JSON](../../results/day02/baseline/summary.json) · [Synthetic](../../results/day02/manifest.csv) · [Replay](../../results/day02/replay.csv) · [Live](../../results/day02/live.jsonl) · [Tests](../../results/day02/tests.log) · [Preview](../../results/day02/preview.png)

Ubuntu 24.04.5 · i5-1240P · Python 3.12.3 · zxing-cpp 3.2.3 · OpenCV 4.14.0
(4 threads) · NumPy 2.6.0 · Pillow 13.0.0 · Git base 9192fdb + Day 02 · seed N/A.

Ba lần làm nóng mỗi manifest, một lần đo mỗi ảnh ở kích thước gốc.
Thời gian tổng bắt đầu khi nhận frame, kết thúc khi có quyết định, không tính
đọc đĩa, chờ camera, vẽ và ghi log. Tử số đọc đúng yêu cầu khớp cả loại và chuỗi.
Read Success Rate chia số đúng cho tất cả ảnh có một mã. Decoding Accuracy chia
số đúng cho số ảnh có một mã trả về payload. Wrong Decode Rate chia số sai cho
tất cả ảnh có một mã. Mẫu số 0 ghi NA.

- SYNTHETIC · 10 QR và 10 DM sạch. 5/5 ca bổ sung đúng trạng thái. Ảnh trắng
  NO_READ, sai cú pháp và SKU đều FAIL dù đọc đúng, xoay 90° PASS, hai mã ERROR.
  14/14 kiểm thử đạt. Camera 99 trả ERROR.
- REAL · Replay dùng 10 ảnh đã chọn, 1280 × 720. Nhãn chuẩn từ QR-01 và DM-01,
  dựa vào thứ tự chụp QR trước. Đây là tập phát triển, không dùng làm test độc lập.
- REAL · Trực tiếp camera 0, cấu hình 1280 × 720. DM frame 81 mất 8,006 ms giải mã
  và 8,236 ms tổng. QR frame 134 mất 14,810 ms và 14,935 ms. Cả hai trả
  `PROD:A01:0001`. Chỉ ghi lần khớp đầu tiên mỗi loại nên không tính tỷ lệ live.
- Giới hạn và kiểm tra thủ công — Không còn mục bắt buộc cho Day 02. Qt cảnh báo
  thiếu plugin Wayland nhưng cửa sổ chạy được. Lỗi đóng cửa sổ cũ có kiểm thử
  mô phỏng, chưa thử lại nút X. Không đánh giá DPM hoặc chứng nhận chất lượng.
- Cần giải thích — Vì sao đọc đúng vẫn FAIL? Finder Pattern khác nhau thế nào?
  Khi nào ECC không đủ? Bước tiếp theo là giữ nguyên baseline và chờ xác nhận.

<details>
<summary>Mẫu ghi kết quả ngày tiếp theo</summary>

```markdown
## Day NN — Tên thí nghiệm

Ngày • Trạng thái (PENDING / PASS / FAIL / BLOCKED) • run_id • commit

### Mục tiêu và tiêu chí nghiệm thu

### Phương pháp và cách chạy lại

Ghi file thay đổi, lệnh, phần cứng, phiên bản, cấu hình, seed và manifest.
Phân loại bằng chứng REAL / SYNTHETIC / SIMULATED / THEORY.

### Kết quả đo

| Nhóm | Số mẫu | Chỉ số | Giá trị | Đơn vị | Bằng chứng |
| --- | --- | --- | --- | --- | --- |

### Phân tích lỗi, giới hạn và kiểm tra còn thiếu

### Kết luận, kiến thức cần giải thích và bước tiếp theo
```

</details>
