"""PySide6：QTimer.singleShot 在事件循环中触发。"""
from __future__ import annotations

import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    state = {"fired": False}

    def on_fire() -> None:
        state["fired"] = True
        app.quit()

    QTimer.singleShot(0, on_fire)
    app.exec()
    print(f"fired={state['fired']}")
    assert state["fired"] is True
    print("PASS")


if __name__ == "__main__":
    main()
