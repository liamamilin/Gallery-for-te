from markdown_it import MarkdownIt


def main():
    md = MarkdownIt("commonmark", {"linkify": True}).enable("linkify")
    html = md.render("访问 https://example.com 了解更多")
    assert "<a" in html and "https://example.com" in html
    print("linkified")
    print("PASS")


if __name__ == "__main__":
    main()
