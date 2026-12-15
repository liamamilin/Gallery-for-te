"""goto：打开 data: URL 并读取标题。"""
from __future__ import annotations

from urllib.parse import quote

from playwright.sync_api import sync_playwright


def main() -> None:
    html = "<!doctype html><title>数据页</title><h1>Hello</h1>"
    url = "data:text/html;charset=utf-8," + quote(html)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        title = page.title()
        text = page.locator("h1").inner_text()
        browser.close()
    print(f"title={title!r} h1={text!r}")
    assert title == "数据页" and text == "Hello"
    print("PASS")


if __name__ == "__main__":
    main()
