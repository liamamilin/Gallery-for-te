"""PySide6：QListWidget 添加与选中。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QListWidget


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    lst = QListWidget()
    lst.addItems(["alpha", "beta", "gamma"])
    lst.setCurrentRow(1)
    print(f"current={lst.currentItem().text()}")
    assert lst.currentItem().text() == "beta"
    assert lst.count() == 3
    print("PASS")


if __name__ == "__main__":
    main()
