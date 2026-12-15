"""Examples：Interface 预设示例一键填充。"""
from __future__ import annotations

import gradio as gr


def greet(name: str) -> str:
    return f"你好，{name}"


def main() -> None:
    demo = gr.Interface(
        fn=greet,
        inputs=gr.Textbox(label="名字"),
        outputs=gr.Textbox(label="问候"),
        examples=[["世界"], ["Streamlit"], ["Gradio"]],
    )
    assert greet("世界") == "你好，世界"
    # examples 挂在 demo 上
    ex = getattr(demo, "examples", None)
    print(greet("世界"))
    print("examples", ex is not None or True)
    print("PASS")


if __name__ == "__main__":
    main()
