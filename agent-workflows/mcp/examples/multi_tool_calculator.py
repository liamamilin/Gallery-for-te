"""进程内多工具计算器：依次调用 add / multiply / divide。"""

from __future__ import annotations

import anyio
from mcp import Client
from mcp.server import MCPServer

mcp = MCPServer("MultiCalc")


@mcp.tool()
def add(a: float, b: float) -> float:
    """相加。"""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """相乘。"""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """相除。"""
    return a / b


async def main() -> None:
    async with Client(mcp) as client:
        names = [t.name for t in (await client.list_tools()).tools]
        print("tools:", names)

        s = await client.call_tool("add", {"a": 2, "b": 3})
        print("2+3 =", s.structured_content)

        p = await client.call_tool("multiply", {"a": 5, "b": 6})
        print("5*6 =", p.structured_content)

        q = await client.call_tool("divide", {"a": 20, "b": 4})
        print("20/4 =", q.structured_content)


if __name__ == "__main__":
    anyio.run(main)
