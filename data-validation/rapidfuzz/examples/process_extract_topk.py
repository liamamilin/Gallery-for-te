"""用 process.extract 取 Top-K 候选，并演示 limit 与分数降序。"""

from rapidfuzz import fuzz, process, utils


def main() -> None:
    choices = [
        "Atlanta Falcons",
        "New York Jets",
        "New York Giants",
        "Dallas Cowboys",
        "New England Patriots",
    ]

    print("== extract Top-3（WRatio + default_process） ==")
    top3 = process.extract(
        "new york jets",
        choices,
        scorer=fuzz.WRatio,
        processor=utils.default_process,
        limit=3,
    )
    for item in top3:
        print(" ", item)
    assert len(top3) == 3
    assert top3[0][0] == "New York Jets"
    assert top3[0][1] == 100.0
    scores = [s for _, s, _ in top3]
    assert scores == sorted(scores, reverse=True)
    # Top-3 应覆盖两支 New York 队（具体第 2/3 名随 scorer 细节可能对调）
    names = {c for c, _, _ in top3}
    assert "New York Jets" in names
    assert "New York Giants" in names or "New England Patriots" in names

    print("== extract Top-2（ratio，无预处理） ==")
    top2 = process.extract("Dallas", choices, scorer=fuzz.ratio, limit=2)
    for item in top2:
        print(" ", item)
    assert top2[0][0] == "Dallas Cowboys"
    assert len(top2) == 2
    print("PASS")


if __name__ == "__main__":
    main()
