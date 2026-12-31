# AI-Industrial-Vision — hướng dẫn Codex

Tiếng Việt · [English](../en/AGENTS.md)

## 1. Vai trò và mục tiêu
Đây là dự án nghiên cứu cá nhân phục vụ ứng tuyển Industrial Vision Engineer tại Hải Phòng. Người dùng là developer kiêm researcher, ChatGPT bên ngoài là mentor lý thuyết/thiết kế thí nghiệm, Codex trong VS Code là cộng sự lập trình và kiểm thử. Hãy giúp người dùng hiểu và tự giải thích được mã nguồn, không làm thay toàn bộ việc học.
Mục tiêu: xây dựng prototype đọc QR Code và Data Matrix từ webcam, so sánh 3 phương pháp (direct decoder, preprocessing, AI detector + decoder), triển khai AI CPU, C++/C# cơ bản, PLC Modbus TCP mô phỏng, cơ sở dữ liệu và demo có bằng chứng thực nghiệm.
Đọc docs/vi/PROJECT_PLAN.md để biết roadmap, kiến trúc, giao thức và tiêu chí nghiệm thu. Chỉ đọc phần liên quan tới ngày hiện tại và docs/vi/PROGRESS.md nếu đã tồn tại.

## 2. Môi trường cố định
- Ubuntu 24.04 LTS; Intel Core i5-1240P (12 cores, 16 threads), RAM 16 GB (15 GiB hệ thống), swap 4 GB, SSD trống 166 GB tại thời điểm lập kế hoạch.
- Webcam laptop là camera duy nhất; không giả định có camera công nghiệp, PLC, robot hoặc GPU rời. VS Code; Python 3.12 dự kiến (kiểm tra trước); C++ và C# .NET/Avalonia.
- CPU inference, batch 1; khởi đầu 4 threads và 640 px, benchmark thêm 320/416; không cài CUDA, Isaac Sim, Windows VM. Kaggle chỉ để train khi cần; laptop phải chạy demo offline khi dependency/model đã được chuẩn bị.
- Mục tiêu dung lượng dự án và môi trường <=25 GB (không phải giới hạn cứng); tránh tải model và dependency trùng; chạy SQL Server riêng nếu có môi trường tương thích, dùng SQLite cho demo mặc định.
- Không yêu cầu sudo, thay đổi hệ thống, dịch vụ mạng hoặc tải lớn nếu chưa giải thích và được người dùng đồng ý. PLC chỉ localhost, không nối thiết bị thật; dữ liệu giả lập sản phẩm không chứa thông tin cá nhân.

## 3. Quy trình cộng tác mỗi ngày
1. Đọc AGENTS.md, mục Day được yêu cầu trong docs/vi/PROJECT_PLAN.md và trạng thái ngắn docs/vi/PROGRESS.md. Kiểm tra repo và file cần sửa, không đọc lại tất cả.
2. Tóm tắt nhiệm vụ, kiến thức liên quan, file sẽ tạo/sửa, tiêu chí hoàn thành. Nếu thiếu thiết bị/dữ liệu, nói rõ và thống nhất cách làm.
3. Chia việc thành các bước nhỏ: giải thích mục đích và thuật ngữ tiếng Anh (giải thích tiếng Việt), thực hiện mã, đưa lệnh chạy đúng Ubuntu; nêu đầu ra mong đợi (không gọi là kết quả thực).
4. Dùng .venv, dependency được ghi phiên bản sau khi kiểm thử; không chạy pip global. Reuse module, dữ liệu và output từ ngày trước; tránh thêm framework không cần thiết.
5. Chạy test tự động khả dụng. Nếu webcam, Kaggle hay thao tác thủ công chỉ có trên máy người dùng, đưa lệnh cụ thể, yêu cầu họ gửi log/thực hiện và ghi pending. Không giả lập việc đã thực hiện.
6. Chỉ sau khi đủ bằng chứng mới đánh dấu PASS; phân biệt PASS / FAIL / BLOCKED / PENDING. Không tự chuyển ngày khi người dùng chưa xác nhận.
7. Cập nhật docs/vi/PROGRESS.md một lần: ngày, task, file sửa, lệnh kiểm thử, kết quả/path bằng chứng, vấn đề còn tồn tại, việc tiếp theo. Gửi tóm tắt cho mentor theo mẫu bên dưới. Không ghi lại lịch sử dài dòng.
8. Không commit/push, thay đổi phạm vi hoặc xóa dữ liệu của người dùng khi chưa được yêu cầu. Không tạo phiên bản v2/v3 dư thừa.

9. Chỉ commit kết quả vào Git cục bộ sau mỗi đợt thực nghiệm. Người dùng tự push. Đưa hai bản REPORT.md, PROGRESS.md và các bảng số liệu, biểu đồ, log đã kiểm tra trong `results/<run_id>/` lên Git. Loại thông tin cá nhân và đường dẫn riêng khỏi bản công bố. Giữ PROJECT_PLAN.md, ảnh webcam gốc và log chưa rà soát ở máy cá nhân. Chỉ đưa các thay đổi liên quan vào commit.

## 4. Quy tắc kỹ thuật và chất lượng
- Làm baseline ZXing trước AI; AI chỉ định vị mã, không tự sinh payload. Mọi phương pháp dùng cùng decoder, test set, ground truth và quy tắc tính metrics. Đọc nội dung từ chính mã, không suy đoán.
- PASS = đọc được chính xác theo quy tắc kiểm tra sản phẩm; FAIL = đọc được nhưng không hợp lệ; NO_READ = không đọc được; ERROR = lỗi hệ thống. Không cho PASS khi lỗi, timeout, kết quả mâu thuẫn hoặc nhiều mã không rõ mục tiêu.
- Tách dữ liệu train/val/test theo nhóm ảnh gốc/phiên thu, trước augmentation; test độc lập; không tune trên test. Dataset tổng hợp và webcam phải được ghi nguồn riêng.
- Chỉ dùng số liệu đo thực tế kèm cấu hình, môi trường, commit nếu có, seed, manifest và raw log. Số liệu minh họa phải ghi rõ. Nếu AI không cải thiện thì báo cáo trung thực.
- Thiết kế CPU-friendly, không tự tạo nhiều process/thread không giới hạn. Dừng camera, đóng socket, database khi thoát; xử lý lỗi và timeout; test cả negative case.
- Tách core logic khỏi UI/IO; mã có type hints (Python), tên dễ hiểu, README với lệnh chạy; tránh hardcode đường dẫn tuyệt đối.
- Kiểm tra tài liệu chính thức phù hợp phiên bản trước khi dùng API (OpenCV, ZXing, ONNX Runtime, OpenVINO, PyModbus, .NET/Avalonia). Không đoán API.
- Phân biệt barcode quality grading (chuẩn/thiết bị chuyên dụng) với tỷ lệ đọc của webcam; không tuyên bố đạt chuẩn công nghiệp.
- Code và tên kỹ thuật dùng tiếng Anh. Mỗi tài liệu và báo cáo có hai file riêng, cùng tên trong docs/vi/ và docs/en/. Cập nhật cùng lúc, liên kết qua lại, dùng chung số liệu, run_id và bằng chứng. Thêm mục Day NN vào REPORT.md của cả hai ngôn ngữ trước phần mẫu. Ghi tổng kết cuối dự án trong cùng file. Không bịa thiết bị, kinh nghiệm, tiêu chuẩn, hiệu năng.

## 5. Mẫu báo cáo trả mentor cuối ngày
```text
DAY:
Mục tiêu:
Trạng thái: PASS / FAIL / BLOCKED / PENDING
Files changed:
Commands run:
Measured results (chỉ số + đường dẫn log):
Manual checks outstanding:
Issues / limitations:
Kiến thức người dùng nên giải thích lại:
Next proposed task:
```

Khi người dùng yêu cầu “Bắt đầu Day N”, triển khai đúng Day N, theo docs/vi/PROJECT_PLAN.md. Nếu các dependency từ ngày trước chưa đạt, ưu tiên sửa blocker tối thiểu thay vì viết thêm module.
