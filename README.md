# Auto Web Tool — Tự động cuộn trang & Viết tiếng Việt

Công cụ desktop nhỏ gọn trên Windows hỗ trợ:
1. **Tự động cuộn trang Google Chrome đang mở** theo tổng thời gian và chu kỳ tùy chỉnh (mô phỏng thao tác đọc tự nhiên).
2. **Tự động gõ nội dung tiếng Việt** từng ký tự chuẩn Unicode (đúng dấu, đúng chính tả) vào đúng ô nhập liệu bạn đặt con trỏ.
3. **Hiển thị dữ liệu dạng 1 cột & Nhóm nội dung** để viết liên tục nhiều đoạn vào ô đã chỉ định.

---

## 1. Cách tải xuống (Dành cho người dùng cuối — Không cần cài Python)

### Cách A: Tải trực tiếp file `.exe` trên GitHub
1. Truy cập kho lưu trữ GitHub của dự án.
2. Vào thư mục `dist/` → bấm vào file **`AutoWebTool.exe`** → bấm nút **Download raw file** (biểu tượng tải xuống ở góc phải).
3. Lưu file về máy tính (ví dụ `Desktop` hoặc `Downloads`).

### Cách B: Tải toàn bộ thư mục bằng Git (dành cho người phát triển)
```powershell
git clone <URL_REPO_CUA_BAN>
cd auto-web-reader
```

---

## 2. Cách khởi động Tool

### Với file `.exe` (Mọi máy Windows 10/11 64-bit)
1. Nhấp đúp vào **`AutoWebTool.exe`**.
2. Nếu Windows hiện cảnh báo bảo mật màu xanh (*"Windows protected your PC"*), bấm **More info (Thông tin thêm)** → **Run anyway (Vẫn chạy)**.
3. Cửa sổ **Auto Web Tool** sẽ hiện nổi ở trên cùng màn hình.

### Với mã nguồn Python (trên máy đã cài môi trường `.venv`)
- Nhấp đúp vào **`Mo_Auto_Tool.bat`**, hoặc chạy lệnh:
  ```powershell
  .\.venv\Scripts\python.exe auto_tool_gui.py
  ```

---

## 3. Hướng dẫn sử dụng nhanh

1. **Mở sẵn trang web** cần đọc trên **Google Chrome**.
2. **Chức năng cuộn trang (Mục 1):**
   - Nhập **Tổng thời gian (phút)** (ví dụ `10`) và **Chu kỳ cuộn (giây)** (ví dụ `60`).
   - Bấm **Bắt đầu cuộn** (hoặc **Dừng** bất cứ lúc nào).
3. **Chức năng viết tiếng Việt (Mục 2, 3, 4):**
   - Dán danh sách nội dung vào ô ở **Mục 2** (mỗi dòng là 1 mục, hoặc ngăn cách các đoạn dài bằng `---`) → bấm **Chuyển vào cột dữ liệu**.
   - *(Tùy chọn)* Nếu muốn viết nhiều dòng liên tục trong 1 lần: giữ `Ctrl` hoặc `Shift` chọn nhiều dòng ở **Mục 3** → bấm **Nhóm các dòng đang chọn** → chọn ký tự **Ngăn cách** (`Xuống dòng`, `Khoảng trắng`, `Dấu phẩy`...).
   - Bấm **Viết 1 dòng đang chọn (3s)** hoặc **Viết liên tục nhóm / các dòng đã chọn (3s)**.
   - **Trong 3 giây đếm ngược**, bấm chuột vào đúng ô nhập liệu trên Google Chrome. Tool sẽ tự gõ từng ký tự tiếng Việt như bàn phím thật.

---

## 4. Các lưu ý quan trọng khi sử dụng

- **Cảnh báo SmartScreen lần đầu:** Vì `AutoWebTool.exe` được đóng gói cá nhân chưa mua chứng chỉ số (Code Signing), Windows Defender có thể hỏi xác nhận ở lần mở đầu tiên. Chọn **More info → Run anyway** để mở.
- **Không di chuyển chuột / đè cửa sổ khác khi đang cuộn:** Tool dùng Windows API mô phỏng thao tác cuộn và gõ phím thật vào cửa sổ đang mở. Trong lúc cuộn hoặc gõ, hạn chế chuyển sang cửa sổ khác đè lên Chrome.
- **Đặt con trỏ đúng ô trước khi hết 3 giây:** Tool **chỉ gõ vào ô bạn đã đặt con trỏ chuột**, giúp tránh gõ nhầm ra ngoài trang web.
- **Hệ điều hành hỗ trợ:** `AutoWebTool.exe` chạy trên **Windows 10 / Windows 11 (64-bit)**. Không chạy trực tiếp trên macOS hoặc Linux.
- **Tài liệu học cách đóng gói `.exe`:** Xem chi tiết các bước và sơ đồ tại [HUONG_DAN_DONG_GOI.md](HUONG_DAN_DONG_GOI.md).
