"""JSONL：写入三行样本再逐行读回（数据集常见格式）。"""
import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    path = root / "fixtures" / "samples.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"id": i, "text": f"doc-{i}"} for i in range(3)]
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    loaded = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                loaded.append(json.loads(line))
    print(loaded)
    assert loaded == rows
    print("PASS")


if __name__ == "__main__":
    main()
