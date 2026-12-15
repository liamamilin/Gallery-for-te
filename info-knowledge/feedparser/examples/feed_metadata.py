"""读取 feed 元数据。"""
import feedparser

RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<title>元数据源</title>
<link>https://example.com/</link>
<description>说明</description>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    feed = {
        "title": d.feed.get("title"),
        "link": d.feed.get("link"),
        "description": d.feed.get("description") or d.feed.get("subtitle"),
    }
    print(f"feed={feed}")
    assert feed["title"] == "元数据源"
    print("PASS")


if __name__ == "__main__":
    main()
