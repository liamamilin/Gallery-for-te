"""解析 Atom 字符串。"""
import feedparser

ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Atom源</title>
  <link href="https://example.com/"/>
  <updated>2024-01-01T00:00:00Z</updated>
  <id>urn:ex:feed</id>
  <entry>
    <title>Hello</title>
    <id>urn:ex:1</id>
    <updated>2024-01-01T00:00:00Z</updated>
    <link href="https://example.com/1"/>
  </entry>
</feed>"""


def main() -> None:
    d = feedparser.parse(ATOM)
    print(f"title={d.feed.title}")
    print(f"entry={d.entries[0].title}")
    assert d.feed.title == "Atom源" and d.entries[0].title == "Hello"
    print("PASS")


if __name__ == "__main__":
    main()
