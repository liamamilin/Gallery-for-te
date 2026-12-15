"""读取 content:encoded。"""
import feedparser

RSS = """<?xml version="1.0"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
<channel>
  <title>F</title>
  <item>
    <title>T</title>
    <content:encoded><![CDATA[<p>正文<b>粗体</b></p>]]></content:encoded>
  </item>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    e = d.entries[0]
    html = e.content[0].value if e.get("content") else e.get("summary")
    print(f"html={html}")
    assert "粗体" in html
    print("PASS")


if __name__ == "__main__":
    main()
