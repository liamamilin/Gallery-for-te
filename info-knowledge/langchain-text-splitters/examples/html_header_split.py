"""HTMLHeaderTextSplitter。"""
from langchain_text_splitters import HTMLHeaderTextSplitter

HTML = """
<html><body>
<h1>产品</h1><p>介绍A</p>
<h2>定价</h2><p>介绍B</p>
</body></html>
"""


def main() -> None:
    splitter = HTMLHeaderTextSplitter(
        headers_to_split_on=[("h1", "Header 1"), ("h2", "Header 2")]
    )
    docs = splitter.split_text(HTML)
    print(f"n={len(docs)}")
    for d in docs:
        print(d.metadata, d.page_content[:40])
    assert len(docs) >= 2
    print("PASS")


if __name__ == "__main__":
    main()
