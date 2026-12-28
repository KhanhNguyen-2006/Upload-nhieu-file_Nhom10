# UDM_10 - Upload nhiều file

Ứng dụng GUI cho phép kéo thả và upload nhiều file lên Server.

## Thành viên

| STT | Họ tên | MSSV | GitHub | Phân công |
|-----|--------|------|--------|-----------|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |

## Kiến trúc

Client–Server qua TCP. Server xử lý mỗi Client trên một luồng riêng.

```
Code/
  Client/   GUI (PySide6)
  Server/   TCP server
  Shared/   protocol, đọc cấu hình
DOCX/       báo cáo
PPTX/       slide
Extra/      tài liệu, minh chứng kiểm thử
```

## Protocol

- Port mặc định: 5000
- Message: 4 byte độ dài (big-endian) + JSON UTF-8, tối đa 64 KB
- Hiện có: `PING` -> `PONG`; lỗi: `{"type": "ERROR", "reason": "..."}`
- Kết nối: Client mở TCP, gửi message, đóng kết nối. Server đóng nếu quá `timeout` giây không nhận được dữ liệu.

## Yêu cầu môi trường

Python 3.10 trở lên.

## Cài đặt

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

## Cấu hình

Sao chép `config.example.json` thành `config.json` rồi sửa:

- `host`: IP của Server mà Client kết nối tới
- `bind_host`: địa chỉ Server lắng nghe
- `port`, `timeout` (giây)

## Chạy

Chạy từ thư mục gốc, mỗi lệnh một cửa sổ terminal:

```bash
python -m Code.Server.server
python -m Code.Client.main
```

## Tiến độ

- [x] Khung repository, kiểm tra kết nối, kéo thả file vào danh sách
- [ ] Upload một file (chia chunk, file tạm `.part`)
- [ ] Upload nhiều file, thanh tiến trình
- [ ] Kiểm tra tên file, kích thước, checksum ở Server
- [ ] Xử lý mất kết nối giữa chừng
- [ ] Functional test, stress test, performance test
- [ ] Báo cáo, slide, video demo

## Video demo

_(bổ sung link)_

## Giới hạn

Chưa upload file; chưa có mã hoá và xác thực.
