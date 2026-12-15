"""wait_for_selector：等待延迟插入的节点出现。"""
from __future__ import annotations

from urllib.parse import quote

from playwright.sync_api import sync_playwright


def main() -> None:
    html = """<!doctype html><body>
    <script>
      setTimeout(() => {
        const el = document.createElement('div');
        el.id = 'late';
        el.textContent = '就绪';
        document.body.appendChild(el);
      }, 200);
    </script></body>"""
    url = "data:text/html;charset=utf-8," + quote(html)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        page.wait_for_selector("#late", state="visible", timeout=5000)
        text = page.locator("#late").inner_text()
        browser.close()
    print(f"text={text!r}")
    assert text == "就绪"
    print("PASS")


if __name__ == "__main__":
    main()
