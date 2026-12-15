"""抽取 entry 字段。"""
import feedparser

RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<title>F</title>
<item>
  <title>T</title>
  <link>https://example.com/t</link>
  <description>S</description>
</item>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    items = [
        {
            "title": e.get("title"),
            "link": e.get("link"),
            "summary": e.get("summary"),
        }
        for e in d.entries
    ]
    print(f"items={items}")
    assert items[0]["title"] == "T" and items[0]["link"].endswith("/t")
    print("PASS")


if __name__ == "__main__":
    main()
