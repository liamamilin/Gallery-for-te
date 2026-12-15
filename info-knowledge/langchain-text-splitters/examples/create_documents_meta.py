"""create_documents 附加 metadata。"""
from langchain_text_splitters import RecursiveCharacterTextSplitter

TEXTS = [
    "文档甲。" + ("内容" * 30),
    "文档乙。" + ("内容" * 30),
]


def main() -> None:
    splitter = RecursiveCharacterTextSplitter(chunk_size=40, chunk_overlap=0)
    docs = splitter.create_documents(
        TEXTS, metadatas=[{"source": "demo.md"}, {"source": "demo.md"}]
    )
    print(f"n_docs={len(docs)}")
    print(f"meta0={docs[0].metadata}")
    assert len(docs) >= 2
    assert docs[0].metadata.get("source") == "demo.md"
    print("PASS")


if __name__ == "__main__":
    main()
