# Auto Web Reader (Python + Playwright)

Công cụ hỗ trợ đọc web và nhập câu trả lời tiếng Việt theo từng nhiệm vụ:
- Không yêu cầu đăng nhập trước.
- Tự động cuộn mượt từ đầu đến cuối trang và chờ đủ thời gian đọc quy định.
- Tự động nhập câu trả lời **từng ký tự giống như gõ từ bàn phím** (chuẩn Unicode NFC tiếng Việt, không lỗi dấu).
- Chạy **từng nhiệm vụ một**: xong nhiệm vụ hiện tại sẽ dừng lại để bạn kiểm tra, **tự bấm sang trang tiếp theo**, rồi mới giao nhiệm vụ kế tiếp.

## 1. Cài đặt môi trường

Mở PowerShell tại `c:\code\tool\auto-web-reader` và chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

## 2. Chuẩn bị câu trả lời & cấu hình

- **[answers.txt](answers.txt)**: Soạn sẵn danh sách câu trả lời theo thứ tự câu hỏi, ngăn cách mỗi câu bằng một dòng `---`. (Bạn cũng có thể dán trực tiếp câu trả lời vào cửa sổ dòng lệnh khi tool hỏi.)
- **[config.json](config.json)**:
  - `start_url`: Link trang bắt đầu (hoặc để `"about:blank"` rồi tự mở link trên trình duyệt).
  - `min_read_seconds` / `max_read_seconds`: Thời gian đọc tối thiểu/tối đa cho mỗi trang (giây).
  - `typing_delay_ms_min` / `typing_delay_ms_max`: Độ trễ giữa mỗi phím khi gõ tiếng Việt (mặc định 25–75 ms).
  - `selectors.answer_input`: Bộ chọn tự động tìm ô nhập (`textarea`, `input[type='text']`, `[contenteditable='true']`). Nếu trang có cấu trúc đặc biệt mà tool chưa tự thấy, bạn chỉ cần click chuột vào ô trả lời trên trình duyệt rồi nhấn Enter.

## 3. Cách sử dụng từng bước

1. Chạy tool:
   ```powershell
   python main.py
   ```
2. Trình duyệt mở ra -> bạn truy cập đến trang cần làm nhiệm vụ đầu tiên.
3. Quay lại cửa sổ dòng lệnh:
   - Nhấn `Enter` để dùng câu trả lời tiếp theo trong `answers.txt`, **hoặc** dán trực tiếp câu trả lời bạn muốn gửi cho trang đó.
   - Gõ `skip` nếu trang đó chỉ cần cuộn và chờ đủ giờ (không cần viết câu trả lời).
   - Gõ `q` để thoát.
4. Tool sẽ tự cuộn từ đầu đến cuối trang, gõ câu trả lời tiếng Việt từng ký tự như bàn phím, và chờ đủ thời gian quy định.
5. Khi xong, tool báo hoàn thành -> bạn tự kiểm tra và **bấm nút chuyển trang** trên trình duyệt -> quay lại dòng lệnh giao nhiệm vụ tiếp theo.
