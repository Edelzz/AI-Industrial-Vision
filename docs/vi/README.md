# AI Industrial Vision

Tiếng Việt · [English](../en/README.md)

**AI Industrial Vision** là dự án nghiên cứu một trạm kiểm tra nhãn sản phẩm
bằng webcam và CPU laptop. Trạm được thiết kế để đọc **QR Code** và **Data Matrix
ECC 200**, kiểm tra mã sản phẩm, lưu lịch sử và gửi quyết định phân loại cho
PLC mô phỏng qua Modbus TCP.

Câu hỏi chính của dự án là **khi nào việc dùng AI để tìm vị trí mã đáng với
thời gian xử lý tăng thêm?** Với nhãn rõ và đủ sáng, bộ giải mã có thể đọc
trực tiếp. Khi mã chỉ chiếm một phần nhỏ trong ảnh hoặc bị nghiêng, dự án sẽ
đo xem việc tìm và cắt riêng vùng mã có giúp đọc đúng nhiều sản phẩm hơn không.

> **Tiến độ · Day 00** — Đã kiểm tra môi trường Python 3.12.3. Phiên kiểm tra
> chưa thấy thiết bị video. Bước tiếp theo là thu ảnh webcam thật. Các chức năng
> giải mã, AI, cơ sở dữ liệu và PLC dưới đây đang ở giai đoạn thiết kế.
> Chưa có số liệu về độ chính xác hay tốc độ.

## Một lượt kiểm tra sản phẩm

Ví dụ, một nhãn chứa chuỗi `PROD:A01:0001`. Trong đó, `A01` là mã mặt hàng
(SKU) và `0001` là số sê-ri. Nếu chuỗi đúng cấu trúc và SKU nằm trong danh
sách cho phép, trạm sẽ trả về `PASS`. Mỗi yêu cầu từ PLC có một mã định danh
để đối chiếu kết quả trên giao diện với bản ghi trong cơ sở dữ liệu.

```mermaid
flowchart TD
    P[PLC mô phỏng] -->|Yêu cầu kiểm tra| I[Webcam hoặc ảnh đã lưu]
    I --> M{Phương pháp đang thử}
    M -->|A| Z["Giải mã bằng ZXing-C++"]
    M -->|B| B[Tiền xử lý bằng OpenCV]
    M -->|C| C[YOLO định vị và cắt vùng mã]
    C --> B
    B --> Z
    Z --> V[Kiểm tra nội dung và xác định trạng thái]
    V --> D[(Lưu lịch sử vào SQLite)]
    D --> U["Giao diện C# Avalonia"]
    D -->|Kết quả kèm ID| P
```

| Trạng thái | Ví dụ | Xử lý dự kiến |
| --- | --- | --- |
| `PASS` | Đọc được mã đúng cấu trúc và SKU hợp lệ | Cho qua |
| `FAIL` | Đọc được mã nhưng SKU ngoài danh sách | Loại |
| `NO_READ` | Không đọc được nội dung mã | Giữ lại để kiểm tra |
| `ERROR` | Camera lỗi, ghi dữ liệu thất bại hoặc có nhiều mã gây nhầm lẫn | Báo lỗi và giữ lại |

## So sánh ba phương pháp

| Phương pháp | Cách xử lý | Câu hỏi cần trả lời |
| --- | --- | --- |
| A · Đọc trực tiếp | Đưa ảnh gốc vào ZXing-C++ | Webcam và bộ giải mã đạt kết quả nào khi chưa xử lý ảnh? |
| B · Tiền xử lý | Dùng OpenCV điều chỉnh độ tương phản hoặc phân ngưỡng trước khi giải mã | Điều kiện ánh sáng nào được cải thiện? Khi nào xử lý ảnh làm mất chi tiết? |
| C · Định vị bằng AI | YOLO tìm vùng mã, cắt ảnh có lề rồi áp dụng B | Mức cải thiện khi định vị mã có bù được độ trễ trên CPU? |

Cả ba phương pháp dùng cùng bộ giải mã và tập ảnh kiểm thử. AI chỉ xác định
vị trí mã. ZXing-C++ đọc nội dung từ ảnh trong cả ba trường hợp.

## Đánh giá kết quả

- **Dữ liệu** — Thu ảnh bình thường, thiếu sáng, quá sáng, phản quang, nhòe
  do chuyển động, nghiêng và chụp xa. Thử cả ảnh không có mã. Tách các phiên
  chụp trước khi tăng cường dữ liệu để tránh đưa ảnh gần trùng vào tập kiểm thử.
- **Độ chính xác** — Đối chiếu cả loại mã và nội dung với nhãn gốc. Báo cáo
  riêng tỷ lệ đọc đúng, đọc sai, không đọc được và đọc nhầm trên ảnh không có mã.
- **Hiệu năng CPU** — Đo độ trễ trung vị (p50), p95, số ảnh xử lý mỗi giây
  và bộ nhớ sử dụng. So sánh PyTorch, ONNX Runtime và OpenVINO khi có thể
  chạy cùng mô hình trên laptop Intel Core i5-1240P.
- **Truy xuất lịch sử** — Kiểm tra từng yêu cầu của PLC có đúng một kết quả
  và kết quả đó nhất quán giữa SQLite, giao diện và bộ phân loại mô phỏng.

**Vì sao cần đo riêng độ chính xác và tỷ lệ PASS?** Nếu số sê-ri thật là
`0001` nhưng hệ thống đọc thành `0007`, chuỗi vẫn có thể đúng định dạng và
được chấp nhận. Trong thí nghiệm, trường hợp này được tính là đọc sai.

## Phạm vi triển khai

Phần xử lý ảnh chính sẽ dùng Python. Dự án cũng dự kiến thử bộ giải mã
C++ độc lập, giao diện C# Avalonia và mô phỏng PLC trên localhost.
Bản demo hướng tới chạy ngoại tuyến trên Ubuntu 24.04 sau khi chuẩn bị thư viện
và mô hình. Kết quả webcam chỉ phản ánh điều kiện thử nghiệm. Dự án không
kết nối dây chuyền thật hay chứng nhận chất lượng in mã theo tiêu chuẩn công nghiệp.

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
