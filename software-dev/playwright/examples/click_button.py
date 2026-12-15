"""click：点击本地 HTML 按钮并读取结果。"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "sample.html"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        page.click("#btn")
        out = page.locator("#out").inner_text()
        browser.close()
    print(f"out={out!r}")
    assert out == "clicked"
    print("PASS")


if __name__ == "__main__":
    main()
