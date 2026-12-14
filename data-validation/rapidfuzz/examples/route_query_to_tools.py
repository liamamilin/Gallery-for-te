"""本地 Agent 路由：把用户自然语言查询模糊匹配到工具描述（无外网）。"""

from rapidfuzz import fuzz, process


TOOLS = {
    "search_docs": "查一下文档里怎么配置 搜索文档 检索配置",
    "run_sql": "run a select on users table 执行 SQL 查询数据库",
    "send_email": "帮我发封邮件提醒同事 发送邮件 邮件通知",
    "create_ticket": "开个支持工单 创建工单",
    "get_weather": "明天北京天气怎么样 查询天气",
}


def route(query: str, score_cutoff: float = 60.0) -> tuple[str | None, float]:
    """对工具描述做 extractOne；低于门槛返回 (None, 0)。"""
    hit = process.extractOne(
        query,
        TOOLS,  # Mapping → 比较 value，第三项返回 key
        scorer=fuzz.partial_ratio,
        score_cutoff=score_cutoff,
    )
    if hit is None:
        return None, 0.0
    # hit = (matched_description, score, tool_name)
    return hit[2], float(hit[1])


def main() -> None:
    cases = [
        ("查一下文档里怎么配置", "search_docs"),
        ("run a select on users table", "run_sql"),
        ("帮我发封邮件提醒同事", "send_email"),
        ("开个支持工单", "create_ticket"),
        ("明天北京天气怎么样", "get_weather"),
        ("zzzz unrelated gibberish xyz", None),
    ]

    for query, expected in cases:
        tool, score = route(query)
        print(f"query={query!r}")
        print(f"  → tool={tool!r} score={score:.2f}")
        assert tool == expected, f"expected {expected!r}, got {tool!r}"

    print("PASS")


if __name__ == "__main__":
    main()
