"""PySide6：QLineEdit textChanged 同步到 QLabel。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QLabel, QLineEdit


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    label = QLabel("")
    edit = QLineEdit()
    edit.textChanged.connect(label.setText)
    edit.setText("你好")
    print(f"label={label.text()}")
    assert label.text() == "你好"
    print("PASS")


if __name__ == "__main__":
    main()
