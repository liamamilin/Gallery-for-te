"""用 rapidfuzz.distance.Levenshtein 计算编辑距离与归一化相似度。"""

from rapidfuzz.distance import Levenshtein


def main() -> None:
    pairs = [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("abc", "abc"),
        ("", "abc"),
    ]

    print("== Levenshtein.distance / normalized_similarity ==")
    for a, b in pairs:
        dist = Levenshtein.distance(a, b)
        sim = Levenshtein.normalized_similarity(a, b)
        print(f"  {a!r} vs {b!r}: distance={dist}  sim={sim:.4f}")

    assert Levenshtein.distance("kitten", "sitting") == 3
    assert Levenshtein.distance("flaw", "lawn") == 2
    assert Levenshtein.distance("abc", "abc") == 0
    assert Levenshtein.normalized_similarity("abc", "abc") == 1.0
    assert Levenshtein.distance("", "abc") == 3

    print("== 自定义权重 weights=(插入, 删除, 替换) ==")
    # 默认 (1,1,1)；加重替换代价后 kitten→sitting 的最优路径距离会变
    d_default = Levenshtein.distance("kitten", "sitting")
    d_heavy_sub = Levenshtein.distance("kitten", "sitting", weights=(1, 1, 2))
    print(f"  default={d_default}  heavy_sub={d_heavy_sub}")
    assert d_heavy_sub >= d_default

    print("PASS")


if __name__ == "__main__":
    main()
