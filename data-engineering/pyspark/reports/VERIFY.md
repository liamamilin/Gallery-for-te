# VERIFY：pyspark Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## HEAVY / 形式验证说明

2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| spark-session-local | basic | formal |
| create-dataframe-rows | basic | formal |
| select-filter | basic | formal |
| groupby-agg | basic | formal |
| window-rank | advanced | analysis |
| join-inner | standard | formal |
| temp-view-sql | standard | formal |
| write-parquet | standard | analysis |

## spark-session-local

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/spark_session_local.py`

## create-dataframe-rows

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/create_dataframe_rows.py`

## select-filter

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/select_filter.py`

## groupby-agg

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/groupby_agg.py`

## window-rank

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/window_rank.py`

## join-inner

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/join_inner.py`

## temp-view-sql

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/temp_view_sql.py`

## write-parquet

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 本机无可用 Java Runtime，PySpark 会话无法端到端启动。
- 命令：`python examples/write_parquet.py`

