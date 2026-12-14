"""演示 ToolError：call_tool 返回 is_error=True 而非抛异常。"""

from __future__ import annotations

import anyio
from mcp import Client
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import TextContent

mcp = MCPServer("ErrorDemo")

CATALOG = {"Dune": "Frank Herbert", "Neuromancer": "William Gibson"}


@mcp.tool()
def get_author(title: str) -> str:
    """按书名查作者；缺失时 raise ToolError。"""
    if title not in CATALOG:
        raise ToolError(f"目录中没有书名 {title!r}")
    return CATALOG[title]


async def main() -> None:
    async with Client(mcp) as client:
        ok = await client.call_tool("get_author", {"title": "Dune"})
        print("ok is_error:", ok.is_error)
        print("ok structured:", ok.structured_content)

        bad = await client.call_tool("get_author", {"title": "Solaris"})
        print("bad is_error:", bad.is_error)
        for block in bad.content:
            if isinstance(block, TextContent):
                print("bad content:", block.text)
        print("bad structured:", bad.structured_content)

        missing = await client.call_tool("no_such_tool", {})
        print("missing is_error:", missing.is_error)
        for block in missing.content:
            if isinstance(block, TextContent):
                print("missing content:", block.text)


if __name__ == "__main__":
    anyio.run(main)
