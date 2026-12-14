# VERIFY：safetensors Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| dtype-roundtrip | local | 0 |
| file-size-vs-pickle | local | 0 |
| metadata-header | local | 0 |
| multi-tensor-dict | local | 0 |
| safe-open-keys | local | 0 |
| save-load-numpy | local | 0 |
| save-load-torch | local | 0 |
| slice-tensor-load | local | 0 |

## dtype-roundtrip

- 状态：`local`
- 命令：`python3 examples/dtype_roundtrip.py`
- 退出码：0
- 完整输出：`reports/logs/dtype_roundtrip.log`

```text
dtypes ok
PASS
```

## file-size-vs-pickle

- 状态：`local`
- 命令：`python3 examples/file_size_vs_pickle.py`
- 退出码：0
- 完整输出：`reports/logs/file_size_vs_pickle.log`

```text
both ok
PASS
```

## metadata-header

- 状态：`local`
- 命令：`python3 examples/metadata_header.py`
- 退出码：0
- 完整输出：`reports/logs/metadata_header.log`

```text
format=pt
PASS
```

## multi-tensor-dict

- 状态：`local`
- 命令：`python3 examples/multi_tensor_dict.py`
- 退出码：0
- 完整输出：`reports/logs/multi_tensor_dict.log`

```text
keys=3
PASS
```

## safe-open-keys

- 状态：`local`
- 命令：`python3 examples/safe_open_keys.py`
- 退出码：0
- 完整输出：`reports/logs/safe_open_keys.log`

```text
keys=['b', 'w']
PASS
```

## save-load-numpy

- 状态：`local`
- 命令：`python3 examples/save_load_numpy.py`
- 退出码：0
- 完整输出：`reports/logs/save_load_numpy.log`

```text
equal=True
PASS
```

## save-load-torch

- 状态：`local`
- 命令：`python3 examples/save_load_torch.py`
- 退出码：0
- 完整输出：`reports/logs/save_load_torch.log`

```text
equal=True
PASS
```

## slice-tensor-load

- 状态：`local`
- 命令：`python3 examples/slice_tensor_load.py`
- 退出码：0
- 完整输出：`reports/logs/slice_tensor_load.log`

```text
row0 ok
PASS
```
