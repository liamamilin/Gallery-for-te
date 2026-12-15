"""PySide6：QPushButton clicked 信号槽。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QPushButton


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    clicks = {"n": 0}

    def on_click() -> None:
        clicks["n"] += 1

    btn = QPushButton("Go")
    btn.clicked.connect(on_click)
    btn.click()
    print(f"clicks={clicks['n']}")
    assert clicks["n"] == 1
    print("PASS")


if __name__ == "__main__":
    main()
