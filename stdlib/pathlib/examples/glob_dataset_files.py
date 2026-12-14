"""rglob：递归找出 fixtures 下全部 .txt 语料。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    base = root / "fixtures" / "corpus"
    (base / "a").mkdir(parents=True, exist_ok=True)
    (base / "b").mkdir(parents=True, exist_ok=True)
    (base / "a" / "1.txt").write_text("one", encoding="utf-8")
    (base / "b" / "2.txt").write_text("two", encoding="utf-8")
    (base / "b" / "ignore.md").write_text("x", encoding="utf-8")
    files = sorted(p.relative_to(base).as_posix() for p in base.rglob("*.txt"))
    print(files)
    assert files == ["a/1.txt", "b/2.txt"]
    print("PASS")


if __name__ == "__main__":
    main()
