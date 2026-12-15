"""按 JS 语言分隔符切分。"""
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

CODE = """
function alpha() {
  return 1;
}

function beta() {
  return 2;
}
"""


def main() -> None:
    splitter = RecursiveCharacterTextSplitter.from_language(
        language=Language.JS, chunk_size=60, chunk_overlap=0
    )
    chunks = splitter.split_text(CODE)
    print(f"n_chunks={len(chunks)}")
    assert len(chunks) >= 2
    print("PASS")


if __name__ == "__main__":
    main()
