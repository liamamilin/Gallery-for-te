"""partition_text 解析纯文本为元素列表。"""
from pathlib import Path
from unstructured.partition.text import partition_text

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "sample.txt"


def main() -> None:
    elements = partition_text(filename=str(SRC))
    print(f"n={len(elements)}")
    for e in elements[:5]:
        print(type(e).__name__, ":", str(e)[:60])
    assert len(elements) >= 1
    joined = " ".join(str(e) for e in elements)
    assert "embedding" in joined or "向量" in joined
    print("PASS")


if __name__ == "__main__":
    main()
