# Tiến độ dự án

Tiếng Việt · [English](../en/PROGRESS.md)

## 2026-12-31 — Chuẩn bị repo

**PASS** cho bước thiết lập Python. **PENDING** cho Day 01.

- Đã đưa AGENTS.md và PROJECT_PLAN.md vào repo, tạo README.md, .gitignore,
  requirements.txt, scripts/check_env.py và trang này.
- `.venv/bin/python scripts/check_env.py` trả về 0 với Python 3.12.3,
  ổ đĩa còn 165,2 GiB. Phiên này không thấy thiết bị video.
- `/usr/bin/python3 scripts/check_env.py` trả về 1 ngoài môi trường ảo như dự kiến.
- `.venv/bin/python -m pip check` không phát hiện xung đột. Chưa cài OpenCV.
- `git check-ignore` xác nhận bỏ qua môi trường ảo, ảnh gốc, .env và model ONNX.

Tiếp theo, kiểm tra quyền truy cập webcam trên máy chủ, thử OpenCV và xây dựng
CLI chụp ảnh theo Day 01 trong kế hoạch trên máy.

Đã thiết lập tài liệu và [báo cáo Day 00](REPORT.md) bằng hai ngôn ngữ.
