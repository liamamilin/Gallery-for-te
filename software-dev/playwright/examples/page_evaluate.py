"""page.evaluate：在页面上下文执行 JS 并返回结果。"""
from __future__ import annotations

from urllib.parse import quote

from playwright.sync_api import sync_playwright


def main() -> None:
    html = "<!doctype html><body data-x='7'></body>"
    url = "data:text/html," + quote(html)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        result = page.evaluate(
            """() => {
              const x = Number(document.body.dataset.x);
              return { doubled: x * 2, href: location.href.slice(0, 12) };
            }"""
        )
        browser.close()
    print(f"result={result}")
    assert result["doubled"] == 14
    assert result["href"].startswith("data:")
    print("PASS")


if __name__ == "__main__":
    main()
