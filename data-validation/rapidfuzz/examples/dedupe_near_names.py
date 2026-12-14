"""对人名/标签列表做近重复去重：相似度超过门槛则合并到代表项。"""

from rapidfuzz import fuzz


def dedupe(names: list[str], threshold: float = 85.0) -> list[str]:
    """保留首次出现的代表名；后续若与任一代表的 WRatio >= threshold 则丢弃。"""
    kept: list[str] = []
    for name in names:
        if any(fuzz.WRatio(name, k) >= threshold for k in kept):
            continue
        kept.append(name)
    return kept


def main() -> None:
    raw = [
        "张伟",
        "张伟",  # 完全重复
        "李娜",
        "李娜 ",  # 仅尾部空白差异（先 strip 再比）
        "Alice Smith",
        "Alice Smth",  # 英文近重复
        "Bob Lee",
    ]
    normalized = [n.strip() for n in raw]

    print("== 两两 WRatio（调门槛依据） ==")
    pairs = [
        ("张伟", "张伟"),
        ("李娜", "李娜"),
        ("Alice Smith", "Alice Smth"),
    ]
    for a, b in pairs:
        print(f"  WRatio({a!r}, {b!r}) = {fuzz.WRatio(a, b):.2f}")

    print("== 原始（已 strip） ==")
    print(normalized)

    print("== threshold=85 去重后 ==")
    cleaned = dedupe(normalized, threshold=85.0)
    print(cleaned)

    assert cleaned.count("张伟") == 1
    assert cleaned.count("李娜") == 1
    assert "Alice Smith" in cleaned
    assert "Alice Smth" not in cleaned  # 被合并进 Alice Smith
    assert "Bob Lee" in cleaned
    print("PASS")


if __name__ == "__main__":
    main()
