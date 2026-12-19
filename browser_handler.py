"""Browser session management using Playwright persistent context."""

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from playwright.sync_api import BrowserContext, Page, sync_playwright


@contextmanager
def open_persistent_browser(profile_dir: str, headless: bool = False) -> Iterator[tuple[BrowserContext, Page]]:
    """Launch Chromium with a persistent user data directory to preserve login sessions."""
    user_data_path = Path(profile_dir).resolve()
    user_data_path.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(user_data_path),
            headless=headless,
            viewport={"width": 1280, "height": 800},
        )
        try:
            page = context.pages[0] if context.pages else context.new_page()
            yield context, page
        finally:
            context.close()
