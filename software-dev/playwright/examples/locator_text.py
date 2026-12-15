"""locator：按角色/文本定位并计数。"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "sample.html"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        heading = page.get_by_role("heading", name="欢迎")
        btn = page.get_by_text("点我")
        assert heading.count() == 1
        assert btn.is_visible()
        browser.close()
    print("heading=1 button_visible=True")
    print("PASS")


if __name__ == "__main__":
    main()
