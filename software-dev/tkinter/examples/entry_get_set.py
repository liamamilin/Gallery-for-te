"""Entry：insert / get / delete 读写文本。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    entry = tk.Entry(root)
    entry.pack()
    entry.insert(0, "你好")
    root.update()
    value = entry.get()
    entry.delete(0, tk.END)
    entry.insert(0, "世界")
    root.update()
    value2 = entry.get()
    root.destroy()

    print(f"first={value!r} second={value2!r}")
    assert value == "你好" and value2 == "世界"
    print("PASS")


if __name__ == "__main__":
    main()
