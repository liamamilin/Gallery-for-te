"""PySide6：创建 QApplication（可设 QT_QPA_PLATFORM=offscreen）。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Gallery")
    print(f"app={app.applicationName()}")
    assert app.applicationName() == "Gallery"
    print("PASS")
    # 不调用 app.exec()，避免阻塞事件循环（形式验证/脚本场景）


if __name__ == "__main__":
    main()
