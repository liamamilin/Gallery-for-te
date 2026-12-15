"""gr.Interface：文本回声函数。"""
from __future__ import annotations

import gradio as gr


def echo(text: str) -> str:
    return f"你说：{text}"


def main() -> None:
    demo = gr.Interface(fn=echo, inputs=gr.Textbox(label="输入"), outputs=gr.Textbox(label="输出"))
    assert echo("你好") == "你说：你好"
    print(echo("你好"))
    print(type(demo).__name__)
    print("PASS")


if __name__ == "__main__":
    main()
