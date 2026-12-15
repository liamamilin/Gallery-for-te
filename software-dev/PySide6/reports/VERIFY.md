# VERIFY：PySide6 Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- 验证模式：**formal-only**（形式验证）
- 原因：案例依赖 Qt GUI / 平台插件；本馆按 HEAVY formal-only 不弹窗口、不端到端实跑。
- 证据：`python3 scripts/verify_examples.py` → 对 `examples/*.py` 执行 `py_compile` 语法检查
- **未实跑**案例脚本；不得将本记录解读为 local

## 汇总

| 案例 | verification | 语法检查 |
|---|---|---|
| qapplication-bootstrap | formal | py_compile |
| widget-pushbutton-signal | formal | py_compile |
| vbox-layout-widgets | formal | py_compile |
| label-lineedit-bind | formal | py_compile |
| list-widget-items | formal | py_compile |
| file-dialog-sketch | formal | py_compile |
| qtimer-single-shot | formal | py_compile |
| mainwindow-menu-actions | formal | py_compile |
| qthread-worker-signal | formal | py_compile |

## 说明

未来可用 `QT_QPA_PLATFORM=offscreen` 尝试无头实跑，但仍须单独记录；当前状态保持 formal。

详见 `reports/verify_run.json`。
