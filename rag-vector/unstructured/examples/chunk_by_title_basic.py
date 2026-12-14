"""chunk_by_title 把元素按标题分块。"""
from pathlib import Path
from unstructured.partition.text import partition_text
from unstructured.chunking.title import chunk_by_title

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    elements = partition_text(filename=str(ROOT / "fixtures" / "sample.txt"))
    chunks = chunk_by_title(elements)
    print(f"elements={len(elements)} chunks={len(chunks)}")
    assert len(chunks) >= 1
    print("first=", str(chunks[0])[:80])
    print("PASS")


if __name__ == "__main__":
    main()
