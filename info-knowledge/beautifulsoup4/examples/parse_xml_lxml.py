"""用 lxml-xml 解析 XML。"""
from bs4 import BeautifulSoup

XML = """<?xml version="1.0"?>
<root>
  <item id="1">一</item>
  <item id="2">二</item>
</root>
"""


def main() -> None:
    soup = BeautifulSoup(XML, "lxml-xml")
    items = [n.get_text(strip=True) for n in soup.find_all("item")]
    print(f"items={items}")
    assert items == ["一", "二"]
    print("PASS")


if __name__ == "__main__":
    main()
