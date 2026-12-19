"""Windows API helpers for focusing Chrome, scrolling smoothly, and typing Vietnamese Unicode text."""

import ctypes
import ctypes.wintypes
import random
import threading
import time
import unicodedata

user32 = ctypes.windll.user32

MOUSEEVENTF_WHEEL = 0x0800
SW_RESTORE = 9

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_RETURN = 0x0D

ULONG_PTR = ctypes.c_uint64 if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_uint32


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.wintypes.LONG),
        ("dy", ctypes.wintypes.LONG),
        ("mouseData", ctypes.wintypes.DWORD),
        ("dwFlags", ctypes.wintypes.DWORD),
        ("time", ctypes.wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.wintypes.WORD),
        ("wScan", ctypes.wintypes.WORD),
        ("dwFlags", ctypes.wintypes.DWORD),
        ("time", ctypes.wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.wintypes.DWORD),
        ("wParamL", ctypes.wintypes.WORD),
        ("wParamH", ctypes.wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.wintypes.DWORD),
        ("union", _INPUT_UNION),
    ]


def find_chrome_hwnd(title_keyword: str = "Google Chrome") -> int | None:
    """Find the first visible top-level window whose title contains title_keyword."""
    matched: list[int] = []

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
            matched.append(hwnd)
            return False
        return True

    user32.EnumWindows(enum_callback, 0)
    return matched[0] if matched else None


def focus_chrome_center(hwnd: int) -> None:
    """Bring Chrome window to foreground and center cursor inside it."""
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    user32.SetCursorPos((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)


def scroll_wheel_down(notches: int = 3) -> None:
    """Send gentle downward mouse wheel ticks."""
    for _ in range(notches):
        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, -120, 0)
        time.sleep(0.25)


def scroll_wheel_up(notches: int = 15) -> None:
    """Scroll upward to return to the top of the page."""
    for _ in range(notches):
        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, 600, 0)
        time.sleep(0.03)


def _send_unicode_char(ch: str) -> None:
    """Send a single character using KEYEVENTF_UNICODE (preserves Vietnamese diacritics)."""
    if ch == "\n":
        events = [
            INPUT(type=INPUT_KEYBOARD, union=_INPUT_UNION(ki=KEYBDINPUT(wVk=VK_RETURN, wScan=0, dwFlags=0))),
            INPUT(
                type=INPUT_KEYBOARD,
                union=_INPUT_UNION(ki=KEYBDINPUT(wVk=VK_RETURN, wScan=0, dwFlags=KEYEVENTF_KEYUP)),
            ),
        ]
    else:
        utf16_bytes = ch.encode("utf-16-le")
        events = []
        for idx in range(0, len(utf16_bytes), 2):
            code_unit = int.from_bytes(utf16_bytes[idx : idx + 2], "little")
            events.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    union=_INPUT_UNION(ki=KEYBDINPUT(wVk=0, wScan=code_unit, dwFlags=KEYEVENTF_UNICODE)),
                )
            )
            events.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    union=_INPUT_UNION(
                        ki=KEYBDINPUT(wVk=0, wScan=code_unit, dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
                    ),
                )
            )

    arr = (INPUT * len(events))(*events)
    user32.SendInput(len(events), arr, ctypes.sizeof(INPUT))


def type_vietnamese_text(
    text: str,
    delay_ms_min: int = 30,
    delay_ms_max: int = 70,
    stop_event: threading.Event | None = None,
) -> bool:
    """Type Vietnamese text character-by-character like a real keyboard."""
    clean_text = unicodedata.normalize("NFC", text.replace("\r\n", "\n"))
    for ch in clean_text:
        if stop_event and stop_event.is_set():
            return False
        _send_unicode_char(ch)
        time.sleep(random.uniform(delay_ms_min / 1000.0, max(delay_ms_min, delay_ms_max) / 1000.0))
    return True
