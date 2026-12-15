"""Menu：级联菜单项并通过 invoke 触发。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    called: list[str] = []

    def do_new() -> None:
        called.append("new")

    menubar = tk.Menu(root)
    file_menu = tk.Menu(menubar, tearoff=0)
    file_menu.add_command(label="新建", command=do_new)
    menubar.add_cascade(label="文件", menu=file_menu)
    root.config(menu=menubar)
    root.update()
    file_menu.invoke(0)
    root.update()
    root.destroy()

    print(f"called={called}")
    assert called == ["new"]
    print("PASS")


if __name__ == "__main__":
    main()
