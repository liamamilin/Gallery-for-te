"""畸形 feed 与 bozo。"""
import feedparser

BAD = """<?xml version="1.0"?><rss version="2.0"><channel>
<title>坏源</title>
<item><title>未闭合
</channel></rss>"""


def main() -> None:
    d = feedparser.parse(BAD)
    print(f"bozo={bool(d.bozo)}")
    if d.bozo:
        print(f"exc_type={type(d.bozo_exception).__name__}")
    assert d.bozo
    print("PASS")


if __name__ == "__main__":
    main()
