# Kế hoạch xây dựng Tool Tự Động Đọc Web & Điền Nội Dung (`auto-web-reader`)

## 1. Mục tiêu
Xây dựng công cụ tự động hỗ trợ các thao tác trên trang web đọc tài liệu:
- Tự động cuộn trang từ đầu đến cuối trang giống thao tác người dùng thật.
- Đảm bảo chờ đủ thời gian quy định trên mỗi trang.
- Tự động điền nội dung / câu trả lời được cấu hình sẵn vào ô nhập liệu khi trang yêu cầu.
- Tự động bấm chuyển sang trang tiếp theo khi đã đủ điều kiện.

## 2. Công nghệ đề xuất
- **Ngôn ngữ:** Python 3.10+
- **Thư viện điều khiển trình duyệt:** Playwright (hỗ trợ Chromium/Chrome ổn định, dễ xử lý sự kiện cuộn, chờ phần tử, lưu phiên đăng nhập).
- **Cấu hình:** File `config.json` (hoặc `.yaml`) để dễ dàng thay đổi URL, thời gian chờ, CSS/XPath selector và nội dung câu trả lời mà không cần sửa code.

## 3. Các bước thực hiện dự kiến

### Bước 1: Khởi tạo môi trường & cấu trúc thư mục
- Tạo môi trường ảo Python (`venv`) và cài đặt `playwright` + trình duyệt Chromium.
- Tổ chức cấu trúc dự án trong `c:\code\tool\auto-web-reader`:
  - `main.py`: Luồng chạy chính.
  - `browser_handler.py`: Quản lý mở trình duyệt, giữ phiên đăng nhập (Persistent Context).
  - `actions.py`: Các hàm cuộn trang mượt, chờ thời gian, điền nội dung, bấm chuyển trang.
  - `config.json`: Cấu hình URL, thời gian, bộ chọn (selector), danh sách câu trả lời.

### Bước 2: Xây dựng luồng đăng nhập & giữ phiên
- Mở trình duyệt ở chế độ hiển thị (`headless=False`) để người dùng có thể tự đăng nhập thủ công ở lần đầu (nếu trang yêu cầu tài khoản), sau đó lưu cookie/session lại cho các lần chạy sau.

### Bước 3: Xây dựng cơ chế cuộn trang & canh thời gian
- Đo chiều cao trang (`scrollHeight`) và cuộn từng đoạn nhỏ theo khoảng thời gian rải đều, kết hợp độ trễ ngẫu nhiên để đảm bảo trang ghi nhận thao tác đọc từ đầu đến cuối.
- Tính toán thời gian đã ở trên trang; nếu chưa đủ thời gian tối thiểu thì chờ thêm cho đủ.

### Bước 4: Xây dựng cơ chế điền câu trả lời & chuyển trang
- Kiểm tra xem trên trang hiện tại có ô nhập câu trả lời hay không (dựa vào selector cấu hình).
- Lấy nội dung câu trả lời tương ứng (theo số trang, từ khóa câu hỏi, hoặc nội dung mặc định được gửi vào) và gõ vào ô nhập liệu.
- Chờ nút "Trang tiếp theo" ở trạng thái khả dụng (enabled) rồi click chuyển trang.

### Bước 5: Ghi log, xử lý lỗi & chạy thử nghiệm
- Ghi log trạng thái từng trang (thời gian bắt đầu/kết thúc, đã điền câu trả lời chưa, lỗi nếu không tìm thấy nút).
- Chạy thử trên trang mẫu hoặc trang thực tế để tinh chỉnh selector và thời gian cho khớp.

## 4. Thông tin cần xác nhận trước khi code
1. Trang web cần chạy có yêu cầu đăng nhập trước không?
2. Câu trả lời gửi vào là **cố định một nội dung**, **danh sách theo thứ tự từng trang**, hay **tùy theo từng câu hỏi**?
3. Bạn muốn dùng **Python + Playwright** hay **Node.js**?
