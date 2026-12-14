"""中文 UTF-8 字符串的模糊匹配：extractOne / ratio，含错别字与部分匹配。"""

from rapidfuzz import fuzz, process


def main() -> None:
    catalog = [
        "北京市朝阳区",
        "上海市浦东新区",
        "广州市天河区",
        "深圳市南山区",
        "杭州市西湖区",
    ]

    print("== 错别字：北进市朝阳区 → 北京市朝阳区 ==")
    best = process.extractOne("北进市朝阳区", catalog, scorer=fuzz.ratio)
    print("结果:", best)
    assert best is not None
    assert best[0] == "北京市朝阳区"
    assert best[1] >= 80

    print("== 部分查询：南山区 → 深圳市南山区（partial_ratio） ==")
    best2 = process.extractOne("南山区", catalog, scorer=fuzz.partial_ratio)
    print("结果:", best2)
    assert best2 is not None
    assert best2[0] == "深圳市南山区"
    assert best2[1] == 100.0

    print("== 直接 fuzz.ratio：完全相同 = 100 ==")
    score = fuzz.ratio("杭州市西湖区", "杭州市西湖区")
    print("分数:", score)
    assert score == 100.0

    print("PASS")


if __name__ == "__main__":
    main()
