"""fill：向 input 填入文本并读取 value。"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "sample.html"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        page.fill("#name", "张三")
        value = page.input_value("#name")
        browser.close()
    print(f"value={value!r}")
    assert value == "张三"
    print("PASS")


if __name__ == "__main__":
    main()
