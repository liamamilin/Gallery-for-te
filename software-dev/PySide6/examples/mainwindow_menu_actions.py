"""PySide6：QMainWindow 菜单与 QAction。"""
from __future__ import annotations

import sys

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMainWindow


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    win = QMainWindow()
    state = {"quit_called": False}

    def do_quit() -> None:
        state["quit_called"] = True

    menu = win.menuBar().addMenu("File")
    act = QAction("Quit", win)
    act.triggered.connect(do_quit)
    menu.addAction(act)
    act.trigger()
    print(f"quit_called={state['quit_called']}")
    assert state["quit_called"] is True
    assert menu.actions()[0].text() == "Quit"
    print("PASS")


if __name__ == "__main__":
    main()
