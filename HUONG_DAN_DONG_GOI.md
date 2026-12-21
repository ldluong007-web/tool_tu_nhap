# Hướng dẫn Đóng gói Tool Python thành Ứng dụng Độc lập (`.exe`)

Tài liệu này ghi lại toàn bộ quy trình, kiến trúc và cách tự đóng gói **Auto Web Tool** thành file `.exe` chạy được trên mọi máy Windows (không cần cài Python hay thư viện).

---

## 1. Nguyên lý hoạt động: Tại sao máy khác không cần cài Python vẫn chạy được?

Thông thường, file `.py` cần trình thông dịch **Python** và các thư viện đi kèm trên máy mới chạy được. Khi dùng **PyInstaller** với cờ `--onefile --windowed`, công cụ sẽ gom:
1. **Python Runtime** (`python314.dll` và thư viện chuẩn như `tkinter`, `ctypes`, `threading`...)
2. **Mã nguồn ứng dụng** (`auto_tool_gui.py`, `win_input.py`)
3. **Bootloader của Windows** (`runw.exe`)

Tất cả được nén vào **1 file duy nhất** là `dist\AutoWebTool.exe`. Khi người dùng ở máy khác nhấp đúp mở `AutoWebTool.exe`, bootloader sẽ tự giải nén tạm vào thư mục `%TEMP%` và chạy ứng dụng ngay lập tức.

---

## 2. Sơ đồ Quy trình Đóng gói & Chạy trên Máy khác

### Sơ đồ 1: Quy trình tạo file `.exe` (trên máy lập trình viên)

```mermaid
flowchart TD
    A["Mã nguồn Python<br/>(auto_tool_gui.py + win_input.py)"] --> B["Môi trường ảo .venv<br/>(Python 3.14 + Tkinter + ctypes)"]
    B --> C["Cài đặt PyInstaller<br/>(pip install pyinstaller)"]
    C --> D["Chạy lệnh đóng gói<br/>(--onefile --windowed)"]
    D --> E["Thư mục build/ & file .spec<br/>(File trung gian)"]
    D --> F["dist/AutoWebTool.exe<br/>(Ứng dụng độc lập hoàn chỉnh)"]
    F --> G["Gửi file AutoWebTool.exe<br/>qua Zalo / Drive / USB"]
```

### Sơ đồ 2: Cơ chế hoạt động khi mở trên máy người dùng

```mermaid
flowchart LR
    U["Người dùng máy khác<br/>(Không cần cài Python)"] -->|Nhấp đúp| EXE["AutoWebTool.exe"]
    subgraph Bên trong AutoWebTool.exe
        BL["Windows Bootloader"] --> PY["Python 3.14 Runtime + Tkinter"]
        PY --> APP["Giao diện AutoWebTool<br/>(auto_tool_gui.py)"]
        APP --> WIN["Windows API<br/>(win_input.py -> user32.dll)"]
    end
    WIN -->|Cuộn trang| CHROME["Cửa sổ Google Chrome đang mở"]
    WIN -->|Gõ phím Unicode| CHROME
```

---

## 3. Các bước thực hiện chi tiết (để tự học & làm lại sau này)

### Bước 1: Thiết kế code tách biệt, ít phụ thuộc
- Giao diện chính ([auto_tool_gui.py](auto_tool_gui.py)) và phần điều khiển Windows ([win_input.py](win_input.py)) chỉ dùng thư viện chuẩn có sẵn của Python (`tkinter`, `ctypes`, `threading`, `unicodedata`, `random`, `time`).
- Nhờ **không phụ thuộc thư viện nặng** (như Playwright hay trình duyệt nhúng), file `.exe` sau khi đóng gói rất nhẹ và khởi động nhanh.

### Bước 2: Tạo môi trường ảo & cài PyInstaller
Mở PowerShell tại thư mục dự án và chạy:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pyinstaller
```

### Bước 3: Đóng gói thành 1 file `.exe` duy nhất
Chạy lệnh PyInstaller:
```powershell
.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --name AutoWebTool --paths . auto_tool_gui.py
```
Ý nghĩa từng tham số:
- `--noconfirm`: Tự động ghi đè nếu đã có bản build cũ, không hỏi lại.
- `--onefile`: Gộp tất cả thành **1 file `.exe` duy nhất** trong thư mục `dist/`.
- `--windowed`: Ẩn cửa sổ dòng lệnh đen (CMD) khi chạy, chỉ hiện cửa sổ giao diện Tkinter.
- `--name AutoWebTool`: Đặt tên file xuất ra là `AutoWebTool.exe`.
- `--paths .`: Chỉ định thư mục hiện tại để PyInstaller tìm thấy module `win_input.py`.

*(Mẹo: Đã tạo sẵn file [build_exe.bat](build_exe.bat) — sau này bạn chỉ cần sửa code xong rồi nhấp đúp file này để tự build lại bản `.exe` mới.)*

### Bước 4: Kiểm tra file `.exe`
- Mở thư mục `dist\AutoWebTool.exe` và chạy thử trước khi gửi.
- Kiểm tra đủ 2 chức năng: **Cuộn trang Chrome** và **Viết tiếng Việt theo nhóm**.

### Bước 5: Gửi cho người khác sử dụng
- Bạn **chỉ cần gửi duy nhất file `dist\AutoWebTool.exe`** (hoặc nén thành `.zip` trước khi gửi qua Zalo/Messenger/Google Drive để tránh bị trình duyệt chặn tải file `.exe`).

---

## 4. Lưu ý quan trọng cho người nhận khi mở lần đầu
1. **Windows SmartScreen (Cảnh báo bảo vệ):** Vì file `.exe` tự đóng gói chưa mua chữ ký số (Code Signing), lần đầu mở trên máy lạ Windows có thể hiện bảng xanh *"Windows protected your PC"*. Người nhận chỉ cần bấm **More info (Thông tin thêm)** -> **Run anyway (Vẫn chạy)**.
2. **Hệ điều hành hỗ trợ:** File hiện tại build trên Windows 64-bit, chạy trên **Windows 10 / Windows 11 (64-bit)** (không chạy trực tiếp trên macOS/Linux).
3. **Trình duyệt:** Máy người nhận cần mở sẵn **Google Chrome** trên màn hình khi dùng chức năng cuộn trang tự động.
