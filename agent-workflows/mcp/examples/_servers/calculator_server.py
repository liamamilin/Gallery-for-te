"""stdio MCP server: multi-tool calculator."""

from mcp.server import MCPServer

mcp = MCPServer("Calculator")


@mcp.tool()
def add(a: float, b: float) -> float:
    """两数相加。"""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """a 减去 b。"""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """两数相乘。"""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """a 除以 b；b 为 0 时抛出 ValueError（协议层记为工具错误）。"""
    if b == 0:
        raise ValueError("division by zero")
    return a / b


if __name__ == "__main__":
    mcp.run(transport="stdio")
