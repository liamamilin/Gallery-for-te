"""进程内：注册固定 URI 文本资源，Client 列出并读取。"""

from __future__ import annotations

import anyio
from mcp import Client
from mcp.server import MCPServer
from mcp.types import TextResourceContents

mcp = MCPServer("ResourceDemo")


@mcp.resource("doc://readme", mime_type="text/plain")
def readme() -> str:
    """项目说明文档（固定 URI）。"""
    return "MCP Gallery：本地可跑的 MCP Python SDK 操作案例。"


@mcp.resource("doc://notes/{topic}")
def notes(topic: str) -> str:
    """按主题读取笔记（URI 模板）。"""
    return f"关于「{topic}」的笔记：用 @mcp.resource 暴露只读数据。"


async def main() -> None:
    async with Client(mcp) as client:
        listed = await client.list_resources()
        print("resources:", [str(r.uri) for r in listed.resources])

        templates = await client.list_resource_templates()
        print(
            "templates:",
            [t.uri_template for t in templates.resource_templates],
        )

        fixed = await client.read_resource("doc://readme")
        for block in fixed.contents:
            if isinstance(block, TextResourceContents):
                print("readme:", block.text)

        templated = await client.read_resource("doc://notes/stdio")
        for block in templated.contents:
            if isinstance(block, TextResourceContents):
                print("notes:", block.text)


if __name__ == "__main__":
    anyio.run(main)
