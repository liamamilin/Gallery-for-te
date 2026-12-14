"""read_text / write_text：保存 Agent 草稿提示词。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    path = root / "fixtures" / "prompt.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("系统：你是助手\n", encoding="utf-8")
    text = path.read_text(encoding="utf-8")
    print(repr(text))
    assert "助手" in text
    print("PASS")


if __name__ == "__main__":
    main()
