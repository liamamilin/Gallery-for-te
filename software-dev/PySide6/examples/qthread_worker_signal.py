"""PySide6：QThread + Worker Signal 回传结果。"""
from __future__ import annotations

import sys

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import QApplication


class Worker(QObject):
    finished = Signal(int)

    @Slot()
    def run(self) -> None:
        self.finished.emit(42)


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    state: dict[str, int | None] = {"result": None}
    thread = QThread()
    worker = Worker()
    worker.moveToThread(thread)
    thread.started.connect(worker.run)

    def on_done(value: int) -> None:
        state["result"] = value
        thread.quit()

    worker.finished.connect(on_done)
    thread.finished.connect(app.quit)
    thread.start()
    app.exec()
    print(f"result={state['result']}")
    assert state["result"] == 42
    print("PASS")


if __name__ == "__main__":
    main()
