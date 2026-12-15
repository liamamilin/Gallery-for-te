"""Themes：Soft 主题应用到 Blocks。"""
from __future__ import annotations

import gradio as gr


def main() -> None:
    theme = gr.themes.Soft()
    with gr.Blocks(theme=theme) as demo:
        gr.Markdown("## Soft 主题")
        gr.Textbox(label="备注", value="theme=Soft")
    assert theme is not None
    print(type(theme).__name__)
    print("PASS")


if __name__ == "__main__":
    main()
