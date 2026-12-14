"""对比 fuzz.WRatio 与 fuzz.QRatio：大小写、子串、空串行为差异。"""

from rapidfuzz import fuzz, utils


def main() -> None:
    print("== 大小写：无 processor 时分数会掉；default_process 后可回到满分 ==")
    a, b = "this is a word", "THIS IS A WORD"
    q_raw = fuzz.QRatio(a, b)
    q_norm = fuzz.QRatio(a, b, processor=utils.default_process)
    w_norm = fuzz.WRatio(a, b, processor=utils.default_process)
    print(f"  QRatio raw={q_raw:.2f}  QRatio+proc={q_norm:.2f}  WRatio+proc={w_norm:.2f}")
    assert q_raw < 50
    assert q_norm == 100.0
    assert w_norm == 100.0

    print("== 子串：WRatio 会组合 partial/token 策略，常高于 QRatio ==")
    s1, s2 = "cowboys", "Dallas Cowboys"
    q = fuzz.QRatio(s1, s2, processor=utils.default_process)
    w = fuzz.WRatio(s1, s2, processor=utils.default_process)
    print(f"  QRatio={q:.2f}  WRatio={w:.2f}")
    assert w >= q
    assert w >= 80

    print("== 空串：QRatio('', '') == 0；ratio 对空串另有约定 ==")
    q_empty = fuzz.QRatio("", "")
    print(f"  QRatio('', '') = {q_empty}")
    assert q_empty == 0

    print("PASS")


if __name__ == "__main__":
    main()
