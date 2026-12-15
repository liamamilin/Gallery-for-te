"""RecursiveCharacterTextSplitter 切分。"""
from langchain_text_splitters import RecursiveCharacterTextSplitter

TEXT = ("段落甲内容。" * 20) + "\n\n" + ("段落乙内容。" * 20) + "\n\n" + ("段落丙内容。" * 20)


def main() -> None:
    splitter = RecursiveCharacterTextSplitter(chunk_size=50, chunk_overlap=10)
    chunks = splitter.split_text(TEXT)
    print(f"n_chunks={len(chunks)}")
    print(f"max_len={max(len(c) for c in chunks)}")
    assert len(chunks) >= 3 and max(len(c) for c in chunks) <= 50
    print("PASS")


if __name__ == "__main__":
    main()
