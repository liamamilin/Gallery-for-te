"""注册 Prompt 模板，list_prompts + get_prompt 渲染消息。"""

from __future__ import annotations

import anyio
from mcp import Client
from mcp.server import MCPServer
from mcp.types import TextContent

mcp = MCPServer("PromptDemo")


@mcp.prompt(title="代码审查")
def code_review(language: str, focus: str) -> str:
    """生成一段代码审查用的用户消息。"""
    return (
        f"请以资深工程师身份审查这段 {language} 代码，"
        f"重点关注：{focus}。列出问题与改进建议。"
    )


@mcp.prompt()
def translate(text: str, target: str = "zh-CN") -> str:
    """生成翻译指令。"""
    return f"把下面内容翻译成 {target}：\n\n{text}"


async def main() -> None:
    async with Client(mcp) as client:
        listed = await client.list_prompts()
        print("prompts:")
        for p in listed.prompts:
            args = [a.name for a in (p.arguments or [])]
            print(f"- {p.name} title={p.title!r} args={args}")

        rendered = await client.get_prompt(
            "code_review",
            {"language": "Python", "focus": "错误处理与类型注解"},
        )
        for msg in rendered.messages:
            content = msg.content
            text = content.text if isinstance(content, TextContent) else str(content)
            print(f"message role={msg.role}: {text}")


if __name__ == "__main__":
    anyio.run(main)
