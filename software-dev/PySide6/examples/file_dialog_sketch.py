"""PySide6：QFileDialog 构造与过滤器（不 exec 弹窗）。"""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QFileDialog


def main() -> None:
    app = QApplication.instance() or QApplication(sys.argv)
    dlg = QFileDialog()
    dlg.setFileMode(QFileDialog.FileMode.ExistingFile)
    dlg.setNameFilter("Python (*.py)")
    mode = dlg.fileMode()
    filt = dlg.nameFilters()[0]
    print(f"mode={mode.name} filter={filt}")
    assert mode == QFileDialog.FileMode.ExistingFile
    assert "Python" in filt
    print("PASS")


if __name__ == "__main__":
    main()
