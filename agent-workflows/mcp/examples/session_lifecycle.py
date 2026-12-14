"""低阶 ClientSession + stdio_client：initialize → list → call → 退出关闭。"""

from __future__ import annotations

import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

SERVER = Path(__file__).resolve().parent / "_servers" / "lifecycle_server.py"


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    print("1) spawn stdio server")
    async with stdio_client(params) as (read, write):
        print("2) open ClientSession")
        async with ClientSession(read, write) as session:
            print("3) initialize")
            init = await session.initialize()
            info = init.server_info
            print("   server:", info.name if info else "?")
            print("   protocol:", init.protocol_version)

            print("4) list_tools")
            tools = await session.list_tools()
            print("   tools:", [t.name for t in tools.tools])

            print("5) call_tool ping")
            result = await session.call_tool("ping")
            text = ""
            for block in result.content:
                if isinstance(block, TextContent):
                    text = block.text
            print("   result:", text)

            print("6) call_tool shout")
            shout = await session.call_tool("shout", {"text": "mcp"})
            for block in shout.content:
                if isinstance(block, TextContent):
                    print("   shout:", block.text)

        print("7) ClientSession closed")
    print("8) stdio transport closed (subprocess shutdown)")


if __name__ == "__main__":
    anyio.run(main)
