"""Grid / Pack：混用几何管理器放置控件。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    frame = tk.Frame(root)
    frame.pack(fill=tk.BOTH, expand=True)
    a = tk.Label(frame, text="A")
    b = tk.Label(frame, text="B")
    a.grid(row=0, column=0)
    b.grid(row=0, column=1)
    footer = tk.Label(root, text="footer")
    footer.pack(side=tk.BOTTOM)
    root.update()
    # 已管理的控件 info 非空
    ga = a.grid_info()
    pf = footer.pack_info()
    root.destroy()

    print(f"grid_a={dict(ga)} pack_footer={dict(pf)}")
    assert ga.get("row") == "0" or ga.get("row") == 0
    assert pf.get("side") == "bottom"
    print("PASS")


if __name__ == "__main__":
    main()
