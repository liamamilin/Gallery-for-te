"""SoupStrainer 按需解析。"""
from bs4 import BeautifulSoup, SoupStrainer

HTML = """
<html><body>
  <nav>导航</nav>
  <div class="content">正文</div>
</body></html>
"""


def main() -> None:
    only = SoupStrainer("div", class_="content")
    soup = BeautifulSoup(HTML, "html.parser", parse_only=only)
    text = soup.get_text(strip=True)
    print(f"text={text}")
    print(f"has_nav={'导航' in soup.get_text()}")
    assert text == "正文" and "导航" not in soup.get_text()
    print("PASS")


if __name__ == "__main__":
    main()
