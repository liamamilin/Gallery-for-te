"""screenshot：截图写入临时文件。"""
from __future__ import annotations

import tempfile
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright


def main() -> None:
    html = "<!doctype html><body style='background:#cde'><h1>截图</h1></body>"
    url = "data:text/html," + quote(html)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "shot.png"
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 320, "height": 200})
            page.goto(url)
            page.screenshot(path=str(out))
            browser.close()
        size = out.stat().st_size
        print(f"path={out.name} bytes={size}")
        assert size > 100
    print("PASS")


if __name__ == "__main__":
    main()
