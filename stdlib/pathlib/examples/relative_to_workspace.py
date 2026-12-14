"""relative_to：把绝对路径变成工作区相对路径（便于展示）。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    f = (root / "fixtures" / "rel.txt")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("x", encoding="utf-8")
    rel = f.resolve().relative_to(root.resolve())
    print(rel.as_posix())
    assert rel.as_posix() == "fixtures/rel.txt"
    print("PASS")


if __name__ == "__main__":
    main()
