"""Automated on-screen demo script for auto-web-reader using demo_page.html."""

import logging
import sys
import time
from pathlib import Path

from actions import ensure_min_read_time, human_scroll_page, human_type_vietnamese
from browser_handler import open_persistent_browser


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logger = logging.getLogger(__name__)

    base_dir = Path(__file__).parent
    demo_url = (base_dir / "demo_page.html").resolve().as_uri()
    scroll_cfg = {
        "step_px_min": 220,
        "step_px_max": 350,
        "delay_sec_min": 0.4,
        "delay_sec_max": 0.8,
    }
    sample_answer = (
        "Tôi đã đọc kỹ toàn bộ nội dung từ đầu đến cuối trang và nắm vững các yêu cầu "
        "về thời gian đọc, thao tác cuộn trang cũng như cách nhập câu trả lời tiếng Việt."
    )

    with open_persistent_browser(profile_dir=str(base_dir / "browser_profile"), headless=False) as (_, page):
        logger.info("Đang mở trang demo: %s", demo_url)
        page.goto(demo_url, wait_until="domcontentloaded")
        time.sleep(1.5)

        start_time = time.monotonic()
        logger.info("Bắt đầu cuộn trang từ đầu đến cuối...")
        human_scroll_page(page, scroll_cfg)

        logger.info("Bắt đầu gõ câu trả lời tiếng Việt theo kiểu bàn phím...")
        human_type_vietnamese(
            page=page,
            selector="#answerInput",
            answer_text=sample_answer,
            delay_ms_min=30,
            delay_ms_max=65,
        )

        ensure_min_read_time(start_time, min_seconds=5.5, max_seconds=6.5)
        logger.info("Hoàn tất demo! Giữ trình duyệt mở 8 giây để bạn quan sát kết quả trên màn hình...")
        time.sleep(8)


if __name__ == "__main__":
    main()
