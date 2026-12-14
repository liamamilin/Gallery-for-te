"""元素列表转为 dict / JSON 可序列化结构。"""
from pathlib import Path
from unstructured.partition.text import partition_text

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    elements = partition_text(filename=str(ROOT / "fixtures" / "sample.txt"))
    dicts = [e.to_dict() for e in elements]
    print(f"n={len(dicts)} keys0={sorted(dicts[0].keys())[:8]}")
    assert "text" in dicts[0] or "type" in dicts[0]
    print("PASS")


if __name__ == "__main__":
    main()
