"""json.load / dump：读写 UTF-8 文件（单 JSON 文档）。"""
import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    path = root / "fixtures" / "config.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"model": "local", "temp": 0.0}
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with path.open(encoding="utf-8") as f:
        back = json.load(f)
    print(back)
    assert back == data
    print("PASS")


if __name__ == "__main__":
    main()
