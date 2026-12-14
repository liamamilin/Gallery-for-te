"""iterdir：只列出目录下一层的 .json 配置。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    cfg = root / "fixtures" / "configs"
    cfg.mkdir(parents=True, exist_ok=True)
    (cfg / "a.json").write_text("{}", encoding="utf-8")
    (cfg / "b.json").write_text("{}", encoding="utf-8")
    (cfg / "note.txt").write_text("x", encoding="utf-8")
    names = sorted(p.name for p in cfg.iterdir() if p.suffix == ".json")
    print(names)
    assert names == ["a.json", "b.json"]
    print("PASS")


if __name__ == "__main__":
    main()
