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

> **Day 02 · PASS** — Method A đọc đúng 20/20 ảnh sạch, 10/10 ảnh webcam đã chọn và cả hai nhãn trực tiếp.

## Day 02 · Method A — Đọc trực tiếp bằng ZXing-C++

| QR Code | Data Matrix ECC 200 |
| --- | --- |
| ![QR](../../results/day02/samples/QR-01.png) | ![DM](../../results/day02/samples/DM-01.png) |
| Ba dấu vuông ở góc | Hai cạnh liền tạo chữ L |

Hai mã cùng chứa `PROD:A01:0001`. Tìm ba ô vuông lớn trên QR và lần theo
hai cạnh đen liền của Data Matrix. Đó là **Finder Pattern**, dấu định vị giúp
xác định hướng. Các ô đen trắng xen kẽ của **Timing Pattern** cho biết nhịp lưới.
Trên QR chúng nối các dấu góc, trên Data Matrix chúng nằm ở hai cạnh còn lại.

- **1D Barcode** biểu diễn dữ liệu bằng bề rộng vạch và khoảng trống theo một chiều.
  **2D Barcode** dùng lưới ô theo hai chiều. Mỗi ô là một **Module**. **Module Size**
  là cạnh ô, có thể đo bằng mm trên nhãn hoặc pixel trên ảnh. Đưa nhãn ra xa
  làm số pixel mỗi ô giảm.
- **Quiet Zone** là khoảng trống bao quanh mã. Khi in, giữ ít nhất bốn module
  mỗi phía cho QR chuẩn và một module cho Data Matrix. Đừng cắt sát phần đen.
- **QR Code Structure** gồm dấu định vị, nhịp lưới, thông tin định dạng và vùng
  dữ liệu kèm mã sửa lỗi. Một số phiên bản có thêm dấu căn chỉnh.
  **Data Matrix ECC 200 Structure** có biên chữ L, hai cạnh xen kẽ và vùng dữ liệu.
  Mã lớn có thể chia thành nhiều vùng.
- **Encoding** biến chuỗi thành các ô theo quy tắc của từng loại mã.
  **Detection** tìm vị trí và hướng. **Recognition** nhận biết loại mã và đọc nó.
  **Decoding** khôi phục nội dung. **Error Correction** dùng phần dư Reed–Solomon
  để sửa một lượng lỗi giới hạn. Nếu không định vị được lưới hoặc quá nhiều
  ký hiệu hỏng, bộ giải mã vẫn có thể thất bại.
- Trong nhà máy, QR có thể liên kết thùng hàng với phiếu sản xuất, còn Data Matrix
  có thể ghi số sê-ri trên linh kiện nhỏ. **Direct Part Marking (DPM)** là khắc
  laser hoặc đột chấm trực tiếp lên chi tiết. Thí nghiệm màn hình chưa đánh giá DPM.

### Chạy từng lệnh từ thư mục gốc

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.day02_samples
python -m scripts.decode --image results/day02/samples/QR-01.png --output example.png
python -m scripts.decode --webcam --check-pair --seconds 90
python -m scripts.decode --webcam
python -m unittest discover -s tests -v
python -m scripts.benchmark_a --out results/day02/run_02
```

Nếu máy mới chưa có môi trường, chạy `python3 -m venv .venv` trước. Chọn đường
dẫn mới cho ảnh kết quả và thư mục mỗi lần đo để tránh ghi đè. Thêm `--replay`
vào lệnh benchmark khi có đủ ảnh gốc Day 01. Dùng hai ảnh phía trên, hiển thị
từng ảnh trên điện thoại hoặc in trên giấy. Giữ đủ viền trắng, tránh chói và
đợi PASS trước khi đổi nhãn. Chế độ `--check-pair` tự đóng khi đủ hai loại mã
đúng chuỗi đã biết. Khi chạy `--webcam` thông thường, nhấn S để ghi kết quả
vào `logs/day02-live.jsonl`, Q hoặc Esc để thoát. Chỉ dùng nhãn giả lập.

### Đọc mã nguồn

1. `scripts/day02_samples.py` tạo nhãn và kiểm tra round-trip sau khi ghi PNG.
   SKU luân phiên A01–A03. Phép xoay 90° chỉ tạo mẫu thử.
2. `src/vision/decoder.py` chuyển ảnh BGR gốc thẳng vào ZXing, lấy mọi polygon
   QR/Data Matrix và đo thời gian. Không có mã trả NO_READ màu vàng. Nhiều mã
   hoặc lỗi trả ERROR màu đỏ kèm lý do. Lỗi mở camera xuất JSON ở terminal.
3. `src/vision/validation.py` kiểm tra đúng chuỗi `PROD:<SKU>:<4 chữ số>` và
   danh sách A01–A03. Hợp lệ trả PASS xanh lá. Sai định dạng hoặc SKU trả FAIL đỏ.
4. `scripts/decode.py` dùng lại camera Day 01, vẽ lên bản sao. `scripts/benchmark_a.py`
   đối chiếu loại mã và nội dung với manifest. Giữ nguyên ảnh và quy tắc này
   khi so sánh các phương pháp sau.

[ZXing-C++ Python](https://github.com/zxing-cpp/zxing-cpp/tree/master/wrappers/python) · [DENSO WAVE QR](https://www.qrcode.com/en/howto/code.html) · [GS1 2D](https://ref.gs1.org/guidelines/2d-in-retail/)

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

## Day 01 · Thu ảnh trên Ubuntu 24.04

Dùng terminal trong phiên đồ họa Ubuntu, tại thư mục gốc của repo. Nếu chưa có
`.venv`, tạo một lần bằng `python3 -m venv .venv`. Bật môi trường trong mỗi
terminal mới. Chỉ cần cài gói lần đầu hoặc khi phiên bản thay đổi.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/check_env.py
python -m scripts.capture --probe
python -m scripts.capture --camera 0 --width 1280 --height 720
```

`--probe` đọc ảnh trong khoảng một giây, ghi thông số rồi đóng camera, không
lưu ảnh. Lệnh cuối mở cửa sổ trực tiếp. Có thể bỏ các tùy chọn để dùng
`configs/camera.toml`. Nếu camera không mở, đóng ứng dụng đang dùng webcam,
kiểm tra công tắc riêng tư và `ls -l /dev/video*`. Thử `--camera 1 --probe`
nếu có thiết bị tương ứng. Hai nút thiết bị có thể thuộc cùng một webcam.

### Nhãn chụp thử

[PDF A4](../../results/day01/labels/labels.pdf) · [PNG / ZIP](../../results/day01/labels/phone.zip) · [CSV](../../results/day01/labels/manifest.csv)

In ở tỷ lệ 100% và cắt theo đường xám, hoặc giải nén ZIP trên điện thoại. Chỉ đưa một nhãn vào khung hình. Dùng cùng nhãn cho cả năm nhóm.

### Quy trình thu 10 ảnh

Cố định laptop và dùng một nhãn giả lập. Giữ mặt nhãn song song với camera.
Chọn vị trí chuẩn mà nhãn rõ nét, đánh dấu khoảng cách bằng thước nếu có.
Giữ nguyên khoảng cách ở nhóm 1–3 và giữ ánh sáng bình thường ở nhóm 1, 4, 5.
Dùng đèn chiếu vào nhãn, tránh chiếu thẳng vào ống kính.

| Phím | Ánh sáng | Khoảng cách | Số ảnh tối thiểu |
| --- | --- | --- | --- |
| 1 | Bình thường | Chuẩn | 2 |
| 2 | Thiếu sáng | Chuẩn | 2 |
| 3 | Sáng mạnh | Chuẩn | 2 |
| 4 | Bình thường | Gần hơn | 2 |
| 5 | Bình thường | Xa hơn | 2 |

1. Chỉnh cảnh thật rồi nhấn phím nhóm trong cửa sổ camera. Phím chỉ gắn nhãn,
   không điều khiển đèn hay thay đổi tiêu cự. Đợi độ sáng và nét ổn định.
2. Nhấn **S** một lần cho mỗi ảnh. Dịch nhãn nhẹ sang bên giữa hai lần,
   tránh giữ phím. Kiểm tra tên nhóm và số ảnh của phiên hiện tại.
3. Nhấn **Q** hoặc **Esc** để thoát. Chạy các lệnh dưới đây.

```bash
python -m scripts.capture --verify
python -m unittest discover -s tests -v
```

Ảnh PNG gốc nằm trong `dataset/raw/<session_id>/`. Mỗi dòng `dataset/day01.csv`
gồm ID, thời điểm nhận ảnh UTC, chiều rộng và cao thực tế, camera index,
ánh sáng, khoảng cách, đường dẫn tương đối từ `dataset/` và ID phiên.
`logs/day01.log` ghi cấu hình, FPS, lần lưu và lỗi. Chỉ chạy một phiên ghi
tại một thời điểm. Bộ kiểm tra đọc lại ảnh của **tất cả phiên**, đối chiếu
kích thước, ID, đường dẫn và số ảnh mỗi nhóm. Hãy tự xem lại độ nét và
điều kiện thật. Hai ảnh gần nhau trong cùng phiên có thể rất giống nhau.

### Từ camera đến ảnh lưu

- **Image Acquisition** là quá trình cảm biến nhận ánh sáng và trả về ảnh số.
  Trong `scripts/capture.py`, `VideoCapture` mở thiết bị, `read()` trả về trạng thái
  và ma trận điểm ảnh. Khối `finally` trả lại camera ngay cả khi đọc lỗi.
- **Camera Resolution** là số điểm ảnh theo chiều rộng × chiều cao.
  `cap.set()` gửi yêu cầu. `frame.shape[:2]` cho biết chiều cao rồi chiều rộng
  thực nhận. `frame.copy()` giúp chữ trên preview không đi vào dữ liệu gốc.
- **Frames Per Second (FPS)** là số khung hình mỗi giây. Vòng lặp lấy số
  khoảng giữa các ảnh chia cho thời gian đo bằng `perf_counter()`. Preview và
  ghi PNG có thể làm FPS giảm. `driver_fps` là thông số driver báo về.
- **Field of View (FOV)** là vùng cảnh nhìn thấy tại mặt phẳng vật. Đặt thước
  ngang tại mặt nhãn và đọc bề rộng nhìn thấy. Lấy số pixel ngang chia cho
  bề rộng đó theo mm để ước lượng pixel/mm ở mặt phẳng này.
- **Working Distance (WD)** là khoảng cách từ phía trước ống kính đến vật.
  Với webcam cố định, đưa vật ra xa thường làm vùng nhìn rộng hơn và mã nhỏ
  hơn trên ảnh dù độ phân giải không đổi. Ghi WD và FOV thực đo để gửi mentor.
- **Exposure Time** là thời gian cảm biến tích lũy ánh sáng. Khi nhãn đang
  di chuyển, phơi sáng dài làm một điểm trên nhãn trải qua nhiều pixel gây nhòe.
- **Rolling Shutter** phơi sáng các hàng lệch thời điểm, có thể làm nhãn chuyển
  động bị xiên. **Global Shutter** phơi sáng các hàng đồng thời nhưng vẫn có
  thể nhòe khi phơi sáng dài. Chưa xác định loại màn trập của webcam này.

`src/vision/acquisition.py` mã hóa ảnh PNG, ghi ảnh rồi mới thêm dòng CSV.
Thời gian UTC là lúc phần mềm nhận ảnh, có thể khác thời điểm cảm biến phơi sáng.

## Báo cáo song ngữ

Dùng cùng tên file trong `docs/vi/` và `docs/en/`. Cập nhật đồng thời cả hai bản.

- [Báo cáo dự án theo ngày](REPORT.md)

Hai bản dùng chung dữ liệu gốc, ảnh và log. Lưu kết quả đo tại
`results/<run_id>/` và dẫn cùng đường dẫn trong cả hai báo cáo.
