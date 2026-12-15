"""短暂 launch 冒烟（prevent_thread_lock），随后 close。"""
from __future__ import annotations

import time

import gradio as gr


def add(a: float, b: float) -> float:
    return float(a) + float(b)


def main() -> None:
    demo = gr.Interface(fn=add, inputs=["number", "number"], outputs="number")
    assert add(1, 2) == 3.0
    # server_port=None 自动选空闲端口，避免占用冲突
    demo.launch(
        prevent_thread_lock=True,
        quiet=True,
        server_name="127.0.0.1",
        server_port=None,
    )
    time.sleep(1.0)
    url = getattr(demo, "local_url", None)
    print("url", url)
    assert url
    demo.close()
    print("PASS")


if __name__ == "__main__":
    main()
