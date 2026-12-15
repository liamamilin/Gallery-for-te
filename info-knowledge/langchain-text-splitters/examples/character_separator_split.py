"""CharacterTextSplitter 按分隔符。"""
from langchain_text_splitters import CharacterTextSplitter

TEXT = "第一段内容足够长用于演示。\n\n第二段内容同样足够长用于演示。"


def main() -> None:
    splitter = CharacterTextSplitter(
        separator="\n\n", chunk_size=40, chunk_overlap=0
    )
    chunks = splitter.split_text(TEXT)
    print(f"chunks={chunks}")
    assert any("第一段" in c for c in chunks)
    assert any("第二段" in c for c in chunks)
    print("PASS")


if __name__ == "__main__":
    main()
