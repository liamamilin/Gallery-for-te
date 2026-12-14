"""partition_html 解析 HTML fixture。"""
from pathlib import Path
from unstructured.partition.html import partition_html

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "sample.html"


def main() -> None:
    elements = partition_html(filename=str(SRC))
    print(f"n={len(elements)}")
    cats = [getattr(e, "category", type(e).__name__) for e in elements]
    print("categories=", cats[:10])
    text = " ".join(str(e) for e in elements)
    assert "Unstructured" in text or "Gallery" in text
    print("PASS")


if __name__ == "__main__":
    main()
