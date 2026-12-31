# Tiến độ dự án

Tiếng Việt · [English](../en/PROGRESS.md)

## 2026-12-31

**Day 01 · PENDING** — Camera 0 đạt 1280 × 720, 10,0 FPS khi đo khoảng một giây không mở preview. Chờ 10 ảnh thật.

- [Camera log](../../results/day01/camera.log) — Phiên 15:14:35 ghi 25 mẫu tốc độ vòng lặp ở 1280 × 720 (24 mẫu 10,0 FPS và 1 mẫu 10,1 FPS). Cuối phiên, Qt báo lỗi `NULL guiReceiver` khi kiểm tra trạng thái cửa sổ. Cần kiểm tra lại thao tác đóng cửa sổ.

8/8 kiểm thử tự động đạt. `python -m scripts.capture --verify` báo thiếu `dataset/day01.csv`. Chưa xác nhận FPS preview hoặc số ảnh thực tế. Đối chiếu kết quả người dùng với CSV và `logs/day01.log` khi có dữ liệu. [File đã sửa, lệnh và bằng chứng](REPORT.md).

SYNTHETIC · 10 cặp QR Code và Data Matrix. Đọc lại đúng nội dung và định dạng 20/20 PNG và 20/20 nhãn trên PDF kết xuất ở 150 dpi. Chưa kiểm tra bản in hoặc màn hình qua webcam.
