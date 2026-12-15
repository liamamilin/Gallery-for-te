"""提取 a[href]。"""
from bs4 import BeautifulSoup

HTML = '<p><a href="/docs">文档</a> <a href="https://example.com">外链</a></p>'


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    links = [
        {"text": a.get_text(strip=True), "href": a.get("href")}
        for a in soup.find_all("a", href=True)
    ]
    print(f"links={links}")
    assert links == [
        {"text": "文档", "href": "/docs"},
        {"text": "外链", "href": "https://example.com"},
    ]
    print("PASS")


if __name__ == "__main__":
    main()
