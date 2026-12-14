"""启发式：文件是单个 JSON 还是 JSONL（首非空白为 [/{ 且整体可 loads）。"""
import json
from pathlib import Path


def detect(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip()
    try:
        json.loads(text)
        return "json"
    except json.JSONDecodeError:
        # 尝试按行
        ok = 0
        for line in text.splitlines():
            if not line.strip():
                continue
            json.loads(line)
            ok += 1
        if ok:
            return "jsonl"
        raise


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    fx = root / "fixtures"
    fx.mkdir(parents=True, exist_ok=True)
    p1 = fx / "one.json"
    p2 = fx / "many.jsonl"
    p1.write_text('{"a": 1}\n', encoding="utf-8")
    p2.write_text('{"a": 1}\n{"a": 2}\n', encoding="utf-8")
    print(detect(p1), detect(p2))
    assert detect(p1) == "json" and detect(p2) == "jsonl"
    print("PASS")


if __name__ == "__main__":
    main()
