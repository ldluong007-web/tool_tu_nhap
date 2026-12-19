"""Interactive entry point for the auto-web-reader tool."""

import json
import logging
import sys
import time
from pathlib import Path
from typing import Any

from actions import ensure_min_read_time, human_scroll_page, human_type_vietnamese
from browser_handler import open_persistent_browser


def setup_logging() -> None:
    """Configure console and file logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("auto_reader.log", encoding="utf-8"),
        ],
    )


def load_config(config_path: Path) -> dict[str, Any]:
    """Load configuration from JSON file."""
    if not config_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file cấu hình: {config_path}")
    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_answers_queue(answers_path: Path) -> list[str]:
    """Load ordered answers separated by '---' lines from a text file."""
    if not answers_path.exists():
        return []
    raw_lines = [
        line for line in answers_path.read_text(encoding="utf-8").splitlines() if not line.strip().startswith("#")
    ]
    blocks = "\n".join(raw_lines).split("\n---\n")
    return [block.strip() for block in blocks if block.strip()]


def prompt_answer_for_task(task_index: int, queued_answers: list[str]) -> str | None:
    """Prompt the user for the answer to use on the current page, or return None to quit."""
    suggested = queued_answers[task_index] if task_index < len(queued_answers) else ""
    print("\n" + "=" * 60)
    print(f"NHIỆM VỤ #{task_index + 1}")
    if suggested:
        print(f"Câu trả lời có sẵn theo thứ tự:\n  \"{suggested}\"")
        user_input = input(
            "Nhấn Enter để dùng câu trên, dán câu khác để thay thế, gõ 'skip' để chỉ đọc/cuộn, hoặc 'q' để thoát: "
        ).strip()
    else:
        user_input = input(
            "Dán câu trả lời cho trang này (hoặc gõ 'skip' để chỉ đọc/cuộn, 'q' để thoát): "
        ).strip()

    if user_input.lower() in {"q", "quit", "exit"}:
        return None
    if user_input.lower() == "skip":
        return ""
    return user_input if user_input else suggested


def run() -> None:
    """Run the interactive task-by-task reading and Vietnamese typing loop."""
    setup_logging()
    logger = logging.getLogger(__name__)

    base_dir = Path(__file__).parent
    config = load_config(base_dir / "config.json")

    start_url = str(config.get("start_url", "about:blank"))
    min_read = float(config.get("min_read_seconds", 30))
    max_read = float(config.get("max_read_seconds", 45))
    selectors = config.get("selectors", {})
    answer_cfg = config.get("answer", {})
    scroll_cfg = config.get("scroll", {})
    profile_dir = str(config.get("profile_dir", "browser_profile"))

    answers_file = base_dir / str(answer_cfg.get("answers_file", "answers.txt"))
    queued_answers = load_answers_queue(answers_file)
    delay_min = int(answer_cfg.get("typing_delay_ms_min", 25))
    delay_max = int(answer_cfg.get("typing_delay_ms_max", 75))

    with open_persistent_browser(profile_dir=profile_dir, headless=False) as (_, page):
        logger.info("Đang mở trình duyệt tại: %s", start_url)
        page.goto(start_url, wait_until="domcontentloaded")
        print("\nTrình duyệt đã mở. Hãy mở đúng trang bạn cần đọc (không cần đăng nhập nếu trang công khai).")

        task_index = 0
        while True:
            answer_text = prompt_answer_for_task(task_index, queued_answers)
            if answer_text is None:
                logger.info("Người dùng đã chọn thoát.")
                break

            logger.info("=== Bắt đầu nhiệm vụ #%d (%s) ===", task_index + 1, page.url)
            page_start_time = time.monotonic()

            human_scroll_page(page, scroll_cfg)

            if answer_text:
                human_type_vietnamese(
                    page=page,
                    selector=selectors.get("answer_input", ""),
                    answer_text=answer_text,
                    delay_ms_min=delay_min,
                    delay_ms_max=delay_max,
                )

            ensure_min_read_time(page_start_time, min_read, max_read)

            print(f"\n>>> Đã xong nhiệm vụ #{task_index + 1}!")
            print(">>> Hãy kiểm tra lại trên trình duyệt và tự bấm chuyển sang trang tiếp theo khi sẵn sàng.")
            task_index += 1

        logger.info("Đã kết thúc phiên làm việc.")


if __name__ == "__main__":
    run()
