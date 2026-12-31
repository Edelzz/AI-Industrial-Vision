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
