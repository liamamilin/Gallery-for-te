"""按 Python 语言分隔符切分。"""
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

CODE = (
    "class A:\n"
    "    def f(self):\n"
    "        return 1\n\n"
    "class B:\n"
    "    def g(self):\n"
    "        return 2\n"
)


def main() -> None:
    splitter = RecursiveCharacterTextSplitter.from_language(
        language=Language.PYTHON, chunk_size=80, chunk_overlap=0
    )
    chunks = splitter.split_text(CODE)
    print(f"n_chunks={len(chunks)}")
    print(chunks[0][:60])
    assert len(chunks) >= 2
    print("PASS")


if __name__ == "__main__":
    main()
