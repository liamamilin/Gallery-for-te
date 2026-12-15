"""解析 RSS 字符串。"""
import feedparser

RSS = """<?xml version="1.0"?>
<rss version="2.0"><channel>
  <title>示例源</title>
  <link>https://example.com/</link>
  <description>演示</description>
  <item>
    <title>第一条</title>
    <link>https://example.com/1</link>
    <guid>1</guid>
  </item>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    print(f"title={d.feed.title}")
    print(f"n={len(d.entries)} bozo={bool(d.bozo)}")
    assert d.feed.title == "示例源" and len(d.entries) == 1 and not d.bozo
    print("PASS")


if __name__ == "__main__":
    main()
