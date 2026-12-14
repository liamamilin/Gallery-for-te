"""最小 MCPServer：注册 echo 工具，进程内 Client 调用验证。"""

from __future__ import annotations

import anyio
from mcp import Client
from mcp.server import MCPServer
from mcp.types import TextContent

mcp = MCPServer("MinimalEcho")


@mcp.tool()
def echo(message: str) -> str:
    """原样返回 message。"""
    return message


async def main() -> None:
    async with Client(mcp) as client:
        caps = client.server_capabilities
        print("capabilities tools:", caps.tools is not None)
        tools = await client.list_tools()
        print("tools:", [t.name for t in tools.tools])
        result = await client.call_tool("echo", {"message": "hello-mcp"})
        for block in result.content:
            if isinstance(block, TextContent):
                print("echo:", block.text)
        print("structured:", result.structured_content)


if __name__ == "__main__":
    anyio.run(main)
