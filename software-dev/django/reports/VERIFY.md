# VERIFY：django Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- 验证模式：**formal-only**（形式验证）
- 原因：Django 为重依赖框架；本馆按 HEAVY formal-only 约定不启 runserver、不强制安装后实跑。
- 证据：`python3 scripts/verify_examples.py` → 对 `examples/*.py` 执行 `py_compile` 语法检查
- **未实跑**案例脚本；不得将本记录解读为 local

## 汇总

| 案例 | verification | 语法检查 |
|---|---|---|
| admin-register-sketch | formal | py_compile |
| forms-validation-clean | formal | py_compile |
| management-command-structure | formal | py_compile |
| middleware-process-request | formal | py_compile |
| migrations-makemigrations-sketch | formal | py_compile |
| orm-model-create-query | formal | py_compile |
| template-render-string | formal | py_compile |
| url-resolve-named | formal | py_compile |
| view-as-function | formal | py_compile |

## 说明

即使部分 ORM/表单案例在安装 Django 后可用内存 SQLite 实跑，本馆仍统一标记 formal。

详见 `reports/verify_run.json`。
