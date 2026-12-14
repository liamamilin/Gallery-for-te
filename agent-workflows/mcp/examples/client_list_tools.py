"""stdio Client：list_tools 打印工具名、描述与 inputSchema。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import anyio
from mcp import Client, StdioServerParameters

SERVER = Path(__file__).resolve().parent / "_servers" / "calculator_server.py"


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with Client(params) as client:
        result = await client.list_tools()
        print(f"共 {len(result.tools)} 个工具：")
        for tool in result.tools:
            print(f"- {tool.name}: {tool.description}")
            schema = tool.input_schema
            print("  inputSchema:", json.dumps(schema, ensure_ascii=False))


if __name__ == "__main__":
    anyio.run(main)
