"""MarkdownHeaderTextSplitter。"""
from langchain_text_splitters import MarkdownHeaderTextSplitter

MD = """# 总览
引言。
## 安装
安装步骤。
## 用法
用法说明。
"""


def main() -> None:
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "Header 1"), ("##", "Header 2")]
    )
    docs = splitter.split_text(MD)
    print(f"n={len(docs)}")
    print(f"meta0={docs[0].metadata}")
    assert len(docs) >= 2
    assert any("Header 1" in d.metadata for d in docs)
    print("PASS")


if __name__ == "__main__":
    main()
