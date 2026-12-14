"""stdio 启动 Echo Server，Client 调用 echo 工具。"""

from __future__ import annotations

import sys
from pathlib import Path

import anyio
from mcp import Client, StdioServerParameters
from mcp.types import TextContent

SERVER = Path(__file__).resolve().parent / "_servers" / "echo_server.py"


async def main() -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER)],
    )
    async with Client(params) as client:
        print("server:", client.server_info.name if client.server_info else "?")
        tools = await client.list_tools()
        print("tools:", [t.name for t in tools.tools])
        result = await client.call_tool("echo", {"message": "你好，MCP"})
        text = ""
        for block in result.content:
            if isinstance(block, TextContent):
                text = block.text
                break
        print("echo:", text)
        print("is_error:", result.is_error)


if __name__ == "__main__":
    anyio.run(main)
