"""stdio MCP server: single echo tool. Spawned by client examples."""

from mcp.server import MCPServer

mcp = MCPServer("EchoServer", instructions="Echo back the message you receive.")


@mcp.tool()
def echo(message: str) -> str:
    """原样返回传入的 message。"""
    return message


if __name__ == "__main__":
    mcp.run(transport="stdio")
