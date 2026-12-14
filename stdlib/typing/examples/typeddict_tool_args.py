"""TypedDict：描述 Agent 工具参数，并做键存在性校验。"""
from typing import TypedDict, get_type_hints


class SearchArgs(TypedDict):
    query: str
    top_k: int


def validate_search(payload: dict) -> SearchArgs:
    hints = get_type_hints(SearchArgs)
    missing = [k for k in hints if k not in payload]
    if missing:
        raise KeyError(f"missing {missing}")
    return SearchArgs(query=str(payload["query"]), top_k=int(payload["top_k"]))


def main() -> None:
    args = validate_search({"query": "asyncio gather", "top_k": 3})
    print(dict(args))
    assert args["top_k"] == 3
    try:
        validate_search({"query": "x"})
    except KeyError as e:
        print("缺字段:", e)
    else:
        raise AssertionError("应缺 top_k")
    print("PASS")


if __name__ == "__main__":
    main()
