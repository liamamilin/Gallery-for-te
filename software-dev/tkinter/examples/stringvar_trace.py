"""StringVar：trace_add 监听写操作。"""
from __future__ import annotations

import tkinter as tk


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    var = tk.StringVar(value="")
    events: list[str] = []

    def on_write(*_args) -> None:
        events.append(var.get())

    var.trace_add("write", on_write)
    var.set("alpha")
    var.set("beta")
    root.update()
    root.destroy()

    print(f"events={events}")
    assert events == ["alpha", "beta"]
    print("PASS")


if __name__ == "__main__":
    main()
