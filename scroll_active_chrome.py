"""Smoothly scroll the currently open Google Chrome window using Windows API (no extra packages needed)."""

import ctypes
import ctypes.wintypes
import random
import sys
import time

user32 = ctypes.windll.user32

MOUSEEVENTF_WHEEL = 0x0800
SW_RESTORE = 9


def find_chrome_hwnd(title_keyword: str = "Google Chrome") -> int | None:
    """Find the first visible top-level window whose title contains title_keyword."""
    matched_hwnds: list[int] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
    def enum_callback(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        if title_keyword.lower() in buffer.value.lower():
            matched_hwnds.append(hwnd)
            return False
        return True

    user32.EnumWindows(enum_callback, 0)
    return matched_hwnds[0] if matched_hwnds else None


def focus_chrome_center(hwnd: int) -> None:
    """Bring Chrome window to foreground and move cursor to the center of its content area."""
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.4)

    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    center_x = (rect.left + rect.right) // 2
    center_y = (rect.top + rect.bottom) // 2
    user32.SetCursorPos(center_x, center_y)


def gentle_scroll_down(notches: int = 3) -> None:
    """Send a few gentle mouse wheel ticks downward."""
    for _ in range(notches):
        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
        time.sleep(0.25)


def scroll_smoothly(duration_seconds: float = 600.0, interval_seconds: float = 60.0) -> None:
    """Scroll the active Chrome window slowly, pausing interval_seconds between scroll steps."""
    hwnd = find_chrome_hwnd("Google Chrome")
    if not hwnd:
        print("Không tìm thấy cửa sổ Google Chrome nào đang mở.")
        sys.exit(1)

    focus_chrome_center(hwnd)
    print(
        f"Đã kết nối cửa sổ Chrome. Bắt đầu cuộn chậm trong {duration_seconds:.0f} giây "
        f"(mỗi {interval_seconds:.0f} giây cuộn 1 lần)..."
    )

    # Scroll up first to ensure starting from the top of the page.
    for _ in range(15):
        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, 600, 0)
        time.sleep(0.03)
    time.sleep(0.5)

    end_time = time.monotonic() + duration_seconds
    step = 0
    while True:
        remaining = end_time - time.monotonic()
        if remaining <= 0:
            break

        gentle_scroll_down(notches=random.randint(3, 5))
        step += 1
        print(f"Đã cuộn lần {step} (còn lại ~{remaining:.0f} giây).")

        sleep_time = min(interval_seconds, max(0.0, end_time - time.monotonic()))
        if sleep_time > 0:
            time.sleep(sleep_time)

    # Final gentle scroll to ensure bottom of page is reached.
    gentle_scroll_down(notches=8)
    print(f"Hoàn tất cuộn trang ({step} lần cuộn trong {duration_seconds:.0f} giây).")


if __name__ == "__main__":
    duration = float(sys.argv[1]) if len(sys.argv) > 1 else 600.0
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    scroll_smoothly(duration_seconds=duration, interval_seconds=interval)
