"""读取元素 category 与 metadata 字段。"""
from pathlib import Path
from unstructured.partition.html import partition_html

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    elements = partition_html(filename=str(ROOT / "fixtures" / "sample.html"))
    for e in elements[:5]:
        meta = getattr(e, "metadata", None)
        print(getattr(e, "category", None), type(e).__name__, getattr(meta, "filename", None) or getattr(meta, "page_number", None))
    assert any(getattr(e, "category", None) for e in elements)
    print("PASS")


if __name__ == "__main__":
    main()
