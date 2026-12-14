# VERIFY：accelerate Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| accelerator-backward | local | 0 |
| accelerator-device | local | 0 |
| accelerator-prepare | local | 0 |
| accelerator-print | local | 0 |
| gather-for-metrics | local | 0 |
| grad-accumulation | local | 0 |
| save-state-checkpoint | local | 0 |
| unwrap-model | local | 0 |

## accelerator-backward

- 状态：`local`
- 命令：`python3 examples/accelerator_backward.py`
- 退出码：0
- 完整输出：`reports/logs/accelerator_backward.log`

```text
changed=True
PASS
```

## accelerator-device

- 状态：`local`
- 命令：`python3 examples/accelerator_device.py`
- 退出码：0
- 完整输出：`reports/logs/accelerator_device.log`

```text
device=cpu
PASS
```

## accelerator-prepare

- 状态：`local`
- 命令：`python3 examples/accelerator_prepare.py`
- 退出码：0
- 完整输出：`reports/logs/accelerator_prepare.log`

```text
torch.Size([4, 2])
PASS
```

## accelerator-print

- 状态：`local`
- 命令：`python3 examples/accelerator_print.py`
- 退出码：0
- 完整输出：`reports/logs/accelerator_print.log`

```text
hello from accelerator
main=True
PASS
```

## gather-for-metrics

- 状态：`local`
- 命令：`python3 examples/gather_for_metrics.py`
- 退出码：0
- 完整输出：`reports/logs/gather_for_metrics.log`

```text
torch.Size([4])
PASS
```

## grad-accumulation

- 状态：`local`
- 命令：`python3 examples/grad_accumulation.py`
- 退出码：0
- 完整输出：`reports/logs/grad_accumulation.log`

```text
steps=2
PASS
```

## save-state-checkpoint

- 状态：`local`
- 命令：`python3 examples/save_state_checkpoint.py`
- 退出码：0
- 完整输出：`reports/logs/save_state_checkpoint.log`

```text
loaded
PASS
```

## unwrap-model

- 状态：`local`
- 命令：`python3 examples/unwrap_model.py`
- 退出码：0
- 完整输出：`reports/logs/unwrap_model.log`

```text
Linear
PASS
```
