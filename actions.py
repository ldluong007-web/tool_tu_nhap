"""Web page automation actions: human-like scrolling, timing, and Vietnamese keyboard typing."""

import logging
import random
import time
import unicodedata
from typing import Any

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)


def human_scroll_page(page: Page, scroll_cfg: dict[str, Any]) -> None:
    """Scroll smoothly from top to bottom of the page like a human reader."""
    step_min = int(scroll_cfg.get("step_px_min", 250))
    step_max = int(scroll_cfg.get("step_px_max", 450))
    delay_min = float(scroll_cfg.get("delay_sec_min", 0.4))
    delay_max = float(scroll_cfg.get("delay_sec_max", 1.1))

    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(0.5)

    current_y = 0
    while True:
        total_height = page.evaluate("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
        viewport_height = page.evaluate("window.innerHeight")
        if current_y + viewport_height >= total_height:
            break

        step = random.randint(step_min, step_max)
        current_y = min(current_y + step, total_height)
        page.evaluate(f"window.scrollTo({{top: {current_y}, behavior: 'smooth'}})")
        time.sleep(random.uniform(delay_min, delay_max))

    # Ensure we reach the very bottom to trigger bottom-scroll listeners.
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    logger.info("Đã cuộn hết trang từ đầu đến cuối.")


def ensure_min_read_time(start_time: float, min_seconds: float, max_seconds: float) -> None:
    """Wait until the elapsed time on the current page meets a randomized target duration."""
    target_duration = random.uniform(min_seconds, max(min_seconds, max_seconds))
    elapsed = time.monotonic() - start_time
    remaining = target_duration - elapsed

    if remaining > 0:
        logger.info("Đang chờ thêm %.1f giây để đủ thời gian đọc (mục tiêu %.1f giây)...", remaining, target_duration)
        time.sleep(remaining)
    else:
        logger.info("Đã đủ thời gian đọc (%.1f giây).", elapsed)


def _has_focused_editable(page: Page) -> bool:
    """Check whether the currently focused element on the page is editable."""
    return bool(
        page.evaluate(
            """() => {
                const el = document.activeElement;
                if (!el) return false;
                const tag = el.tagName ? el.tagName.toLowerCase() : '';
                return tag === 'textarea' || tag === 'input' || el.isContentEditable;
            }"""
        )
    )


def _find_target_input(page: Page, selector: str) -> Locator | None:
    """Find the first visible input element matching the selector."""
    if not selector:
        return None
    locator = page.locator(selector).first
    try:
        if locator.count() > 0 and locator.is_visible():
            return locator
    except PlaywrightTimeoutError:
        pass
    return None


def human_type_vietnamese(
    page: Page,
    selector: str,
    answer_text: str,
    delay_ms_min: int = 25,
    delay_ms_max: int = 75,
) -> bool:
    """Type Vietnamese Unicode text character-by-character like a real keyboard."""
    clean_text = unicodedata.normalize("NFC", answer_text.replace("\r\n", "\n").strip())
    if not clean_text:
        logger.info("Không có nội dung câu trả lời để nhập.")
        return False

    target = _find_target_input(page, selector)
    if target is not None:
        target.scroll_into_view_if_needed()
        target.click()
        target.fill("")
    elif not _has_focused_editable(page):
        input("Không tự động thấy ô nhập liệu. Hãy bấm chuột vào ô trả lời trên trình duyệt rồi nhấn Enter tại đây...")
        if not _has_focused_editable(page):
            logger.warning("Vẫn chưa có ô nhập liệu nào được chọn trên trang.")
            return False

    for ch in clean_text:
        page.keyboard.insert_text(ch)
        time.sleep(random.uniform(delay_ms_min / 1000.0, max(delay_ms_min, delay_ms_max) / 1000.0))

    logger.info("Đã nhập xong câu trả lời (%d ký tự) theo kiểu bàn phím.", len(clean_text))
    return True
