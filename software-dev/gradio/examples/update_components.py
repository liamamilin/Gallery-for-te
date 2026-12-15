"""组件更新：Button 点击后用 gr.update 改 Label。"""
from __future__ import annotations

import gradio as gr


def bump(n: int):
    n = int(n or 0) + 1
    return n, gr.update(value=f"计数={n}")


def main() -> None:
    with gr.Blocks() as demo:
        n = gr.State(0)
        btn = gr.Button("+1")
        label = gr.Label(value="计数=0")
        btn.click(bump, inputs=n, outputs=[n, label])

    new_n, upd = bump(2)
    assert new_n == 3
    assert isinstance(upd, dict)
    assert upd.get("value") == "计数=3"
    print(new_n, upd)
    print("PASS")


if __name__ == "__main__":
    main()
