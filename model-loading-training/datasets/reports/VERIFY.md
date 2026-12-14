# VERIFY：datasets Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| concatenate-datasets | local | 0 |
| filter-rows | local | 0 |
| from-csv-local | local | 0 |
| from-dict-local | local | 0 |
| map-transform | local | 0 |
| rename-remove-columns | local | 0 |
| select-shuffle | local | 0 |
| set-format-torch | local | 0 |
| train-test-split | local | 0 |

## concatenate-datasets

- 状态：`local`
- 命令：`python3 examples/concatenate_datasets.py`
- 退出码：0
- 完整输出：`reports/logs/concatenate_datasets.log`

```text
n=5
PASS
```

## filter-rows

- 状态：`local`
- 命令：`python3 examples/filter_rows.py`
- 退出码：0
- 完整输出：`reports/logs/filter_rows.log`

```text
n=1
PASS
```

## from-csv-local

- 状态：`local`
- 命令：`python3 examples/from_csv_local.py`
- 退出码：0
- 完整输出：`reports/logs/from_csv_local.log`

```text
n=2
PASS
```

## from-dict-local

- 状态：`local`
- 命令：`python3 examples/from_dict_local.py`
- 退出码：0
- 完整输出：`reports/logs/from_dict_local.log`

```text
n=3 cols=['text', 'label']
PASS
```

## map-transform

- 状态：`local`
- 命令：`python3 examples/map_transform.py`
- 退出码：0
- 完整输出：`reports/logs/map_transform.log`

```text
HELLO
PASS
```

## rename-remove-columns

- 状态：`local`
- 命令：`python3 examples/rename_remove_columns.py`
- 退出码：0
- 完整输出：`reports/logs/rename_remove_columns.log`

```text
cols=['prompt']
PASS
```

## select-shuffle

- 状态：`local`
- 命令：`python3 examples/select_shuffle.py`
- 退出码：0
- 完整输出：`reports/logs/select_shuffle.log`

```text
n=3
PASS
```

## set-format-torch

- 状态：`local`
- 命令：`python3 examples/set_format_torch.py`
- 退出码：0
- 完整输出：`reports/logs/set_format_torch.log`

```text
type=Tensor
PASS
```

## train-test-split

- 状态：`local`
- 命令：`python3 examples/train_test_split.py`
- 退出码：0
- 完整输出：`reports/logs/train_test_split.log`

```text
train=8 test=2
PASS
```
