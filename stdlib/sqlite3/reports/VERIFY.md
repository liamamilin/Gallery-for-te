# VERIFY：sqlite3 Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| aggregate-group-by | local | 0 |
| connection-context | local | 0 |
| create-table-insert | local | 0 |
| executemany-bulk | local | 0 |
| in-memory-db | local | 0 |
| join-query | local | 0 |
| parameterized-query | local | 0 |
| row-factory-dict | local | 0 |
| transaction-rollback | local | 0 |

## aggregate-group-by

- 状态：`local`
- 命令：`python3 examples/aggregate_group_by.py`
- 退出码：0
- 完整输出：`reports/logs/aggregate_group_by.log`

```text
[('a', 30), ('b', 5)]
PASS
```

## connection-context

- 状态：`local`
- 命令：`python3 examples/connection_context.py`
- 退出码：0
- 完整输出：`reports/logs/connection_context.log`

```text
n=1
PASS
```

## create-table-insert

- 状态：`local`
- 命令：`python3 examples/create_table_insert.py`
- 退出码：0
- 完整输出：`reports/logs/create_table_insert.log`

```text
('alice', 1)
PASS
```

## executemany-bulk

- 状态：`local`
- 命令：`python3 examples/executemany_bulk.py`
- 退出码：0
- 完整输出：`reports/logs/executemany_bulk.log`

```text
count=3
PASS
```

## in-memory-db

- 状态：`local`
- 命令：`python3 examples/in_memory_db.py`
- 退出码：0
- 完整输出：`reports/logs/in_memory_db.log`

```text
ok
PASS
```

## join-query

- 状态：`local`
- 命令：`python3 examples/join_query.py`
- 退出码：0
- 完整输出：`reports/logs/join_query.log`

```text
[('alice', 10)]
PASS
```

## parameterized-query

- 状态：`local`
- 命令：`python3 examples/parameterized_query.py`
- 退出码：0
- 完整输出：`reports/logs/parameterized_query.log`

```text
('bob',)
PASS
```

## row-factory-dict

- 状态：`local`
- 命令：`python3 examples/row_factory_dict.py`
- 退出码：0
- 完整输出：`reports/logs/row_factory_dict.log`

```text
alice
PASS
```

## transaction-rollback

- 状态：`local`
- 命令：`python3 examples/transaction_rollback.py`
- 退出码：0
- 完整输出：`reports/logs/transaction_rollback.log`

```text
after_rollback=0 after_commit=1
PASS
```
