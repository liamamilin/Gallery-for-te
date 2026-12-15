"""Canvas：画矩形与文字并查询 item 类型。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    canvas = tk.Canvas(root, width=200, height=100)
    canvas.pack()
    rect = canvas.create_rectangle(10, 10, 80, 60, fill="skyblue")
    text = canvas.create_text(100, 50, text="图")
    root.update()
    types = {rect: canvas.type(rect), text: canvas.type(text)}
    root.destroy()

    print(f"types={types}")
    assert types[rect] == "rectangle" and types[text] == "text"
    print("PASS")


if __name__ == "__main__":
    main()
