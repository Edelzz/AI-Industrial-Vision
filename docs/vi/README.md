# AI Industrial Vision

Tiếng Việt · [English](../en/README.md)

Dự án nghiên cứu đọc QR Code và Data Matrix ECC 200 từ webcam trên CPU.
Câu hỏi chính là tiền xử lý ảnh và AI định vị mã giúp đọc đúng thêm bao nhiêu
trường hợp, với chi phí bao nhiêu mili giây cho mỗi lần kiểm tra.

**Hiện trạng** — Đã có môi trường Python và công cụ kiểm tra ban đầu.
Day 01 chưa bắt đầu. Chưa có demo camera, decoder hay kết quả benchmark.

## Khởi động trên Ubuntu 24.04

Cần Python 3.12 có mô-đun venv. Chạy từ thư mục gốc của repo.
Chỉ tạo môi trường một lần trên mỗi máy.

```bash
python3 -m venv .venv
```

Mỗi lần mở terminal mới, chạy hai lệnh sau.

```bash
source .venv/bin/activate
python scripts/check_env.py
```

Script hiển thị phiên bản Python, hệ điều hành, dung lượng trống và các thiết bị
video mà phiên hiện tại nhìn thấy. Mã thoát 0 xác nhận Python từ 3.12 và môi trường
ảo đang hoạt động. Script không mở webcam. Nếu thấy `none visible`, kiểm tra
`ls -l /dev/video*` trong terminal trên máy Ubuntu có webcam.

Bước này chỉ dùng thư viện chuẩn. Khi có thư viện đã kiểm thử trong
[requirements.txt](../../requirements.txt), cài bằng `python -m pip install -r requirements.txt`
trong môi trường ảo.

## Thiết kế thí nghiệm

| Phương pháp | Quy trình dự kiến |
| --- | --- |
| A | Đọc trực tiếp ảnh gốc bằng ZXing-C++ |
| B | Tiền xử lý bằng OpenCV rồi đọc bằng ZXing-C++ |
| C | Dùng YOLO định vị vùng mã, cắt ảnh có lề rồi áp dụng B |

Cả ba dùng chung tập kiểm thử và nội dung mã đã biết để đo tỷ lệ đọc đúng,
đọc sai, không đọc được và độ trễ. AI chỉ định vị mã. Một chuỗi đúng định dạng
sản phẩm vẫn có thể khác nội dung mã thật, nên cần đánh giá riêng độ chính xác
và trạng thái PASS của sản phẩm.

Các bước tích hợp dự kiến gồm lưu lịch sử bằng SQLite, hiển thị bằng C# Avalonia
và mô phỏng PLC qua Modbus TCP trên localhost.

## Bắt đầu Day 01

Mục tiêu đầu tiên là mở webcam, ghi độ phân giải và FPS thực tế, lưu 10 ảnh
với ánh sáng và khoảng cách khác nhau cùng bảng mô tả từng ảnh.
Lưu ảnh gốc tại `dataset/raw/` trên máy cá nhân. Chỉ dùng nhãn sản phẩm giả lập.

- [Tiến độ và việc tiếp theo](PROGRESS.md)
- [Hướng dẫn cộng tác với Codex](AGENTS.md)

## Báo cáo song ngữ

Dùng cùng tên file trong `docs/vi/` và `docs/en/`. Cập nhật đồng thời cả hai bản.

- [Báo cáo dự án theo ngày](REPORT.md)

Hai bản dùng chung dữ liệu gốc, ảnh và log. Lưu kết quả đo tại
`results/<run_id>/` và dẫn cùng đường dẫn trong cả hai báo cáo.
