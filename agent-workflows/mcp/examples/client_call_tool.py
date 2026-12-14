"""stdio Client：call_tool 调用 add，打印文本与结构化结果。"""

from __future__ import annotations

import sys
from pathlib import Path

import anyio
from mcp import Client, StdioServerParameters
from mcp.types import TextContent

SERVER = Path(__file__).resolve().parent / "_servers" / "calculator_server.py"


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with Client(params) as client:
        result = await client.call_tool("add", {"a": 19, "b": 23})
        text = None
        for block in result.content:
            if isinstance(block, TextContent):
                text = block.text
                break
        print("content:", text)
        print("structured_content:", result.structured_content)
        print("is_error:", result.is_error)


if __name__ == "__main__":
    anyio.run(main)
