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

**Day 01 · PENDING** — Camera 0 đạt 1280 × 720, 10,0 FPS khi đo khoảng một giây không mở preview. Chờ 10 ảnh thật.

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
- Kiểm tra thủ công · PENDING — Chưa có kết quả người dùng xác nhận về FPS preview, phím lưu/thoát, số ảnh mỗi nhóm, WD hoặc FOV.
- Giới hạn — `--verify` báo thiếu `dataset/day01.csv`. Chưa thấy thư mục `dataset/` trong repo. Mục tiêu 10 ảnh thuộc 5 nhóm chưa được xác minh. Ảnh tạm của kiểm thử không tính vào kết quả thu ảnh.
- Cần giải thích — Vì sao FOV thay đổi khi độ phân giải giữ nguyên? Khi nào phơi sáng dài gây nhòe? Vì sao FPS preview khác driver?
- Việc tiếp theo — Chụp hai ảnh mỗi nhóm, thử phím S/Q/Esc, kiểm tra độ nét, FPS preview, WD và FOV rồi chạy `python -m scripts.capture --verify`.


SYNTHETIC · 10 cặp QR Code và Data Matrix. Đọc lại đúng nội dung và định dạng 20/20 PNG và 20/20 nhãn trên PDF kết xuất ở 150 dpi. Chưa kiểm tra bản in hoặc màn hình qua webcam. [CSV](../../results/day01/labels/manifest.csv) · `python -m scripts.generate_labels`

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
