# Tiến độ dự án

Tiếng Việt · [English](../en/PROGRESS.md)

## 2026-12-31

**Day 01 · PASS** — Đã xác minh 10 ảnh webcam 1280 × 720, mỗi nhóm có một QR Code và một Data Matrix.

- [Camera log](../../results/day01/camera.log) — Phiên 15:14:35 ghi 25 mẫu tốc độ vòng lặp ở 1280 × 720 (24 mẫu 10,0 FPS và 1 mẫu 10,1 FPS). Cuối phiên, Qt báo lỗi `NULL guiReceiver` khi kiểm tra trạng thái cửa sổ. Cần kiểm tra lại thao tác đóng cửa sổ.

Đã xóa 4 ảnh phiên trước và 2 ảnh lặp trong phiên mới, cập nhật manifest. `python -m scripts.capture --verify` PASS. [Webcam CSV](../../results/day01/webcam.csv) · 10/10 `PROD:A01:0001`. Chưa xác minh phần trăm sáng màn hình, khoảng cách theo cm và FOV.
