"""ttk.Treeview：插入行列并读取选中值。"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    tree = ttk.Treeview(root, columns=("size",), show="headings")
    tree.heading("size", text="大小")
    tree.pack()
    iid = tree.insert("", tk.END, values=("42KB",))
    tree.selection_set(iid)
    root.update()
    sel = tree.selection()
    vals = tree.item(sel[0], "values") if sel else ()
    root.destroy()

    print(f"sel={sel} values={vals}")
    assert sel == (iid,) and vals == ("42KB",)
    print("PASS")


if __name__ == "__main__":
    main()
