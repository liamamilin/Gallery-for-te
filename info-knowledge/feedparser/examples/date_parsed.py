"""published_parsed 时间。"""
import feedparser

RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<title>F</title>
<item>
  <title>T</title>
  <pubDate>Mon, 15 Jan 2024 12:00:00 GMT</pubDate>
</item>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    st = d.entries[0].published_parsed
    print(f"year={st.tm_year} month={st.tm_mon}")
    assert st.tm_year == 2024 and st.tm_mon == 1
    print("PASS")


if __name__ == "__main__":
    main()
