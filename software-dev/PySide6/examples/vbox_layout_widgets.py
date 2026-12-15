"""PySide6：QVBoxLayout 排列 Label + Button。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    win = QWidget()
    layout = QVBoxLayout(win)
    layout.addWidget(QLabel("Title"))
    layout.addWidget(QPushButton("OK"))
    print(f"count={layout.count()}")
    assert layout.count() == 2
    print("PASS")


if __name__ == "__main__":
    main()
