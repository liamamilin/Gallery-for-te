"""gr.Blocks：Textbox + Button 触发大写转换。"""
from __future__ import annotations

import gradio as gr


def to_upper(text: str) -> str:
    return (text or "").upper()


def main() -> None:
    with gr.Blocks() as demo:
        inp = gr.Textbox(label="原文")
        btn = gr.Button("转大写")
        out = gr.Textbox(label="结果")
        btn.click(to_upper, inputs=inp, outputs=out)
    assert to_upper("hi") == "HI"
    print(to_upper("hi"))
    print("fns", len(demo.fns) if hasattr(demo, "fns") else "ok")
    print("PASS")


if __name__ == "__main__":
    main()
