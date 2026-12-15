# VERIFY：sqlalchemy Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| engine-sqlite-connect | basic | local |
| orm-create-insert | basic | local |
| orm-select-filter | basic | local |
| orm-update-delete | standard | local |
| orm-join-orders | standard | local |
| core-table-insert-select | basic | local |
| transaction-rollback | standard | local |
| orm-get-by-pk | basic | local |

## engine-sqlite-connect

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/engine_sqlite_connect.py`

## orm-create-insert

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/orm_create_insert.py`

## orm-select-filter

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/orm_select_filter.py`

## orm-update-delete

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/orm_update_delete.py`

## orm-join-orders

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/orm_join_orders.py`

## core-table-insert-select

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/core_table_insert_select.py`

## transaction-rollback

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/transaction_rollback.py`

## orm-get-by-pk

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/orm_get_by_pk.py`

