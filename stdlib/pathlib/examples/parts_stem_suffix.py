"""parts / stem / suffix：从数据文件名提取信息。"""
from pathlib import Path


def main() -> None:
    p = Path("data/train/shard-001.jsonl")
    print("parts", p.parts)
    print("stem", p.stem, "suffix", p.suffix, "name", p.name)
    assert p.stem == "shard-001" and p.suffix == ".jsonl"
    assert p.with_suffix(".json").name == "shard-001.json"
    print("PASS")


if __name__ == "__main__":
    main()
