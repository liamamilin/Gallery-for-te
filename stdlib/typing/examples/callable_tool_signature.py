"""Callable[[...], ...]：注册表保存工具函数签名。"""
from typing import Callable

ToolFn = Callable[[str], dict]


def echo_tool(q: str) -> dict:
    return {"q": q, "n": len(q)}


def main() -> None:
    registry: dict[str, ToolFn] = {"echo": echo_tool}
    out = registry["echo"]("agent")
    print(out)
    assert out == {"q": "agent", "n": 5}
    print("PASS")


if __name__ == "__main__":
    main()
