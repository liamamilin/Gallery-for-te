"""Button：点击 command 回调。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    clicked: list[str] = []

    def on_click() -> None:
        clicked.append("ok")

    btn = tk.Button(root, text="运行", command=on_click)
    btn.pack()
    root.update()
    btn.invoke()
    root.update()
    root.destroy()

    print(f"clicked={clicked}")
    assert clicked == ["ok"]
    print("PASS")


if __name__ == "__main__":
    main()
