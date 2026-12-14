"""用 score_cutoff 过滤低分匹配：extractOne 可返回 None；scorer 低于门槛返回 0。"""

from rapidfuzz import fuzz, process


def main() -> None:
    choices = ["alpha", "beta", "gamma", "alphabet"]

    print("== extractOne：cutoff=80，能命中 alphabet ==")
    hit = process.extractOne("alphabt", choices, scorer=fuzz.ratio, score_cutoff=80)
    print("结果:", hit)
    assert hit is not None
    assert hit[0] == "alphabet"
    assert hit[1] >= 80

    print("== extractOne：cutoff=95，无合格项 → None ==")
    miss = process.extractOne("zzzzz", choices, scorer=fuzz.ratio, score_cutoff=95)
    print("结果:", miss)
    assert miss is None

    print("== extract：cutoff=70，只保留高分项 ==")
    filtered = process.extract("alpha", choices, scorer=fuzz.ratio, score_cutoff=70, limit=None)
    for item in filtered:
        print(" ", item)
    assert all(s >= 70 for _, s, _ in filtered)
    names = [n for n, _, _ in filtered]
    assert "alpha" in names
    assert "alphabet" in names
    assert "beta" not in names

    print("== fuzz.ratio 自身的 score_cutoff：低于门槛返回 0 ==")
    raw = fuzz.ratio("kitten", "sitting")
    cut = fuzz.ratio("kitten", "sitting", score_cutoff=90)
    print(f"  raw={raw:.2f}  cutoff90={cut:.2f}")
    assert raw > 0
    assert cut == 0.0 or cut < 90  # 实际低于 90 时应为 0
    assert cut == 0.0

    print("PASS")


if __name__ == "__main__":
    main()
