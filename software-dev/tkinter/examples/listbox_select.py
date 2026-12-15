"""Listbox：插入项并读取当前选中。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    lb = tk.Listbox(root)
    for item in ("苹果", "香蕉", "樱桃"):
        lb.insert(tk.END, item)
    lb.pack()
    lb.selection_set(1)
    root.update()
    idxs = lb.curselection()
    text = lb.get(idxs[0]) if idxs else None
    root.destroy()

    print(f"idxs={idxs} text={text!r}")
    assert idxs == (1,) and text == "香蕉"
    print("PASS")


if __name__ == "__main__":
    main()
