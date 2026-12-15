"""文件输入：读取上传文本文件内容长度。"""
from __future__ import annotations

from pathlib import Path

import gradio as gr


def summarize(file_obj) -> str:
    if file_obj is None:
        return "无文件"
    path = file_obj if isinstance(file_obj, (str, Path)) else getattr(file_obj, "name", None)
    data = Path(path).read_bytes()
    return f"bytes={len(data)}"


def main() -> None:
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "hello.txt"
    fixture.parent.mkdir(parents=True, exist_ok=True)
    fixture.write_text("hello gradio\n", encoding="utf-8")

    with gr.Blocks() as demo:
        f = gr.File(label="文本文件", file_types=[".txt"])
        out = gr.Textbox(label="摘要")
        f.change(summarize, inputs=f, outputs=out)

    assert summarize(str(fixture)) == f"bytes={fixture.stat().st_size}"
    print(summarize(str(fixture)))
    print("PASS")


if __name__ == "__main__":
    main()
