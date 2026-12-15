# VERIFY：duckdb Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| sql-select-values | basic | local |
| groupby-sum | basic | local |
| window-running-sum | standard | local |
| join-two-tables | basic | local |
| read-csv-auto | basic | local |
| parquet-roundtrip | standard | local |
| pandas-relation | standard | local |
| param-query | basic | local |
| create-table-as | basic | local |

## sql-select-values

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/sql_select_values.py`

## groupby-sum

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/groupby_sum.py`

## window-running-sum

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/window_running_sum.py`

## join-two-tables

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/join_two_tables.py`

## read-csv-auto

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/read_csv_auto.py`

## parquet-roundtrip

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/parquet_roundtrip.py`

## pandas-relation

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/pandas_relation.py`

## param-query

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/param_query.py`

## create-table-as

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/create_table_as.py`

