"""遍历并过滤条目。"""
import feedparser

RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<title>F</title>
<item><title>日常笔记</title></item>
<item><title>产品发布</title></item>
<item><title>随笔</title></item>
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(RSS)
    hit = [e.title for e in d.entries if "发布" in e.title]
    print(f"hit={hit}")
    assert hit == ["产品发布"]
    print("PASS")


if __name__ == "__main__":
    main()
