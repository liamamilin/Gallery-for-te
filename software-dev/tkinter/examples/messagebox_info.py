"""messagebox：校验 API；默认跳过阻塞式弹窗（设 TK_SHOW_MESSAGEBOX=1 可手动看）。"""
from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    root.update()

    assert callable(messagebox.showinfo)
    assert callable(messagebox.askyesno)
    assert messagebox.INFO == "info"
    assert messagebox.YES == "yes"

    if os.environ.get("TK_SHOW_MESSAGEBOX") == "1":
        # 交互环境：会阻塞直到点击
        messagebox.showinfo("提示", "案例库测试", parent=root)
        mode = "interactive-shown"
    else:
        # 自动化：不调用模态对话框，避免无人点击挂死
        mode = "api-only-skip-modal"

    root.destroy()
    print(f"mode={mode} showinfo_return_doc=ok")
    print("PASS")


if __name__ == "__main__":
    main()
