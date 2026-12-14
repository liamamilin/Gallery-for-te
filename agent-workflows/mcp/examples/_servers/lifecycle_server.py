"""stdio MCP server used by session-lifecycle example."""

from mcp.server import MCPServer

mcp = MCPServer("LifecycleDemo")


@mcp.tool()
def ping() -> str:
    """健康检查：返回 pong。"""
    return "pong"


@mcp.tool()
def shout(text: str) -> str:
    """把 text 转成大写。"""
    return text.upper()


if __name__ == "__main__":
    mcp.run(transport="stdio")
