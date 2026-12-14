"""本地 Fake：校验 LLM 工具调用 arguments（search_docs），无外网、无真实 API。"""

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

# 模拟某 Agent 暴露的 tool 参数 Schema（OpenAI tools 风格的 parameters 片段）
TOOL_ARGS_SCHEMA = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "minLength": 1, "maxLength": 200},
        "top_k": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
        "filters": {
            "type": "object",
            "properties": {
                "lang": {"type": "string", "enum": ["zh", "en"]},
                "since": {"type": "string", "format": "date"},
            },
            "additionalProperties": False,
        },
    },
    "required": ["query"],
    "additionalProperties": False,
}


def fake_model_tool_call(round_id: int) -> dict:
    """本地脚本化『模型输出』，不是任何真实 LLM SDK。"""
    if round_id == 1:
        # 缺 query、多了未知字段
        return {"top_k": 3, "unknown": True}
    if round_id == 2:
        # top_k 越界、since 不是 date
        return {"query": "jsonschema FormatChecker", "top_k": 99, "filters": {"since": "昨天"}}
    # 合格
    return {
        "query": "jsonschema FormatChecker",
        "top_k": 5,
        "filters": {"lang": "zh", "since": "2026-12-01"},
    }


def main() -> None:
    validator = Draft202012Validator(TOOL_ARGS_SCHEMA, format_checker=FormatChecker())

    print("== 第 1 次：缺必填 + 额外字段 ==")
    args1 = fake_model_tool_call(1)
    errs1 = list(validator.iter_errors(args1))
    keys1 = sorted({e.validator for e in errs1})
    print("arguments:", args1)
    print("错误关键字:", keys1)
    assert "required" in keys1
    assert "additionalProperties" in keys1

    print("== 第 2 次：top_k 越界 / since 非 date ==")
    args2 = fake_model_tool_call(2)
    errs2 = list(validator.iter_errors(args2))
    keys2 = {e.validator for e in errs2}
    paths2 = [".".join(str(p) for p in e.absolute_path) for e in errs2]
    print("arguments:", args2)
    print("路径:", paths2)
    print("关键字:", sorted(keys2))
    assert "maximum" in keys2
    assert "format" in keys2

    print("== 第 3 次：合格，可交给本地工具执行 ==")
    args3 = fake_model_tool_call(3)
    try:
        validator.validate(args3)
    except ValidationError:
        raise AssertionError("第 3 次应通过")
    print("可执行 arguments:", args3)

    print("PASS")


if __name__ == "__main__":
    main()
