"""对比 fuzz.ratio / partial_ratio / token_sort_ratio / token_set_ratio 对同一对字符串的分数差异。"""

from rapidfuzz import fuzz


def main() -> None:
    pairs = [
        ("fuzzy wuzzy was a bear", "wuzzy fuzzy was a bear"),
        ("new york mets", "new york mets vs atlanta braves"),
        ("mariners vs angels", "los angeles angels of anaheim vs seattle mariners"),
        ("hello world", "hello"),
    ]

    scorers = [
        ("ratio", fuzz.ratio),
        ("partial_ratio", fuzz.partial_ratio),
        ("token_sort_ratio", fuzz.token_sort_ratio),
        ("token_set_ratio", fuzz.token_set_ratio),
    ]

    for a, b in pairs:
        print(f"== {a!r} vs {b!r} ==")
        scores = {}
        for name, fn in scorers:
            score = fn(a, b)
            scores[name] = score
            print(f"  {name:18s} {score:.2f}")
        # 词序交换时 token_sort / token_set 应明显高于 ratio
        if a == "fuzzy wuzzy was a bear":
            assert scores["token_sort_ratio"] > scores["ratio"]
            assert scores["token_set_ratio"] >= scores["token_sort_ratio"]
        # 查询是长串子串时 partial_ratio 应高于 ratio
        if a == "new york mets":
            assert scores["partial_ratio"] > scores["ratio"]

    print("PASS")


if __name__ == "__main__":
    main()
