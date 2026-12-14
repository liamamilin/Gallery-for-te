"""JSONL 坏行：捕获 JSONDecodeError 并跳过，统计成功/失败。"""
import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    path = root / "fixtures" / "messy.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '{"ok": true}\n' "not-json\n" '{"ok": false}\n',
        encoding="utf-8",
    )
    good, bad = [], 0
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            good.append(json.loads(line))
        except json.JSONDecodeError as e:
            bad += 1
            print(f"跳过第 {i} 行: {e.msg}")
    print("good", good, "bad", bad)
    assert len(good) == 2 and bad == 1
    print("PASS")


if __name__ == "__main__":
    main()
