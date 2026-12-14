"""用 process.extractOne 从候选名单中取出与查询最相似的一项。"""

from rapidfuzz import fuzz, process, utils


def main() -> None:
    choices = [
        "Atlanta Falcons",
        "New York Jets",
        "New York Giants",
        "Dallas Cowboys",
    ]

    print("== 默认 WRatio，无预处理 ==")
    best = process.extractOne("cowboys", choices)
    print("结果:", best)
    assert best is not None
    choice, score, idx = best
    assert choice == "Dallas Cowboys"
    assert idx == 3
    assert score > 80

    print("== 指定 scorer + default_process（大小写/标点归一） ==")
    best2 = process.extractOne(
        "NEW YORK jets!!!",
        choices,
        scorer=fuzz.WRatio,
        processor=utils.default_process,
    )
    print("结果:", best2)
    assert best2 is not None
    assert best2[0] == "New York Jets"
    assert best2[1] == 100.0

    print("== 查询与名单完全无关时仍返回最高分项 ==")
    best3 = process.extractOne("zzzzz", choices, scorer=fuzz.ratio)
    print("结果:", best3)
    assert best3 is not None
    assert best3[1] < 50

    print("PASS")


if __name__ == "__main__":
    main()
