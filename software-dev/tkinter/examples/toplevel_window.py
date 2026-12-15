"""Toplevel：创建子窗口并设置标题。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    top = tk.Toplevel(root)
    top.title("详情")
    top.withdraw()
    lbl = tk.Label(top, text="子窗口")
    lbl.pack()
    root.update()
    title = top.title()
    children = [w for w in root.winfo_children() if isinstance(w, tk.Toplevel)]
    top.destroy()
    root.destroy()

    print(f"title={title!r} toplevels={len(children)}")
    assert title == "详情" and len(children) >= 1
    print("PASS")


if __name__ == "__main__":
    main()
