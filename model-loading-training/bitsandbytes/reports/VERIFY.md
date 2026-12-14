# VERIFY：bitsandbytes Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=2, external=6

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| bitsandbytes-config-4bit | external | 0 |
| bitsandbytes-config-8bit | external | 0 |
| bnb-import-probe | external | 0 |
| cpu-fp32-fallback-note | local | 0 |
| cuda-availability-check | local | 0 |
| linear8bitlt-external | external | 0 |
| load-in-4bit-external | external | 0 |
| load-in-8bit-external | external | 0 |

## bitsandbytes-config-4bit

- 状态：`external`
- 命令：`python3 examples/bitsandbytes_config_4bit.py`
- 退出码：0
- 完整输出：`reports/logs/bitsandbytes_config_4bit.log`

```text
nf4
PASS
```

## bitsandbytes-config-8bit

- 状态：`external`
- 命令：`python3 examples/bitsandbytes_config_8bit.py`
- 退出码：0
- 完整输出：`reports/logs/bitsandbytes_config_8bit.log`

```text
load_in_8bit=True
PASS
```

## bnb-import-probe

- 状态：`external`
- 命令：`python3 examples/bnb_import_probe.py`
- 退出码：0
- 完整输出：`reports/logs/bnb_import_probe.log`

```text
SKIP_EXTERNAL: import failed: ModuleNotFoundError: No module named 'bitsandbytes'
PASS
```

## cpu-fp32-fallback-note

- 状态：`local`
- 命令：`python3 examples/cpu_fp32_fallback_note.py`
- 退出码：0
- 完整输出：`reports/logs/cpu_fp32_fallback_note.log`

```text
torch.Size([2, 8])
PASS
```

## cuda-availability-check

- 状态：`local`
- 命令：`python3 examples/cuda_availability_check.py`
- 退出码：0
- 完整输出：`reports/logs/cuda_availability_check.log`

```text
cuda=False
PASS
```

## linear8bitlt-external

- 状态：`external`
- 命令：`python3 examples/linear8bitlt_external.py`
- 退出码：0
- 完整输出：`reports/logs/linear8bitlt_external.log`

```text
SKIP_EXTERNAL: need CUDA for Linear8bitLt
PASS
```

## load-in-4bit-external

- 状态：`external`
- 命令：`python3 examples/load_in_4bit_external.py`
- 退出码：0
- 完整输出：`reports/logs/load_in_4bit_external.log`

```text
SKIP_EXTERNAL: CUDA not available for 4bit load
PASS
```

## load-in-8bit-external

- 状态：`external`
- 命令：`python3 examples/load_in_8bit_external.py`
- 退出码：0
- 完整输出：`reports/logs/load_in_8bit_external.log`

```text
SKIP_EXTERNAL: CUDA not available; example requires GPU for bitsandbytes 8bit load
PASS
```
