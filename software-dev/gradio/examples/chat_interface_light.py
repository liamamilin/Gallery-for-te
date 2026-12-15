"""gr.ChatInterface：轻量聊天回复（Gradio 6 单参数 fn）。"""
from __future__ import annotations

import gradio as gr


def reply(message: str, history=None) -> str:
    # Gradio 6 ChatInterface 仍可能传入 history；保持双参兼容
    return f"收到：{message}"


def main() -> None:
    demo = gr.ChatInterface(fn=reply)
    assert reply("ping") == "收到：ping"
    print(reply("ping"))
    print(type(demo).__name__)
    print("PASS")


if __name__ == "__main__":
    main()
