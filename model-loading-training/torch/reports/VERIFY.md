# VERIFY：torch Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| autograd-backward | local | 0 |
| dataloader-batch | local | 0 |
| device-cpu-select | local | 0 |
| loss-optimizer-step | local | 0 |
| nn-module-forward | local | 0 |
| no-grad-inference | local | 0 |
| save-load-state-dict | local | 0 |
| tensor-basics-ops | local | 0 |
| tiny-train-loop-cpu | local | 0 |

## autograd-backward

- 状态：`local`
- 命令：`python3 examples/autograd_backward.py`
- 退出码：0
- 完整输出：`reports/logs/autograd_backward.log`

```text
grad=tensor([2., 4.])
PASS
```

## dataloader-batch

- 状态：`local`
- 命令：`python3 examples/dataloader_batch.py`
- 退出码：0
- 完整输出：`reports/logs/dataloader_batch.log`

```text
batches=3 last=torch.Size([2, 1])
PASS
```

## device-cpu-select

- 状态：`local`
- 命令：`python3 examples/device_cpu_select.py`
- 退出码：0
- 完整输出：`reports/logs/device_cpu_select.log`

```text
device=cpu
PASS
```

## loss-optimizer-step

- 状态：`local`
- 命令：`python3 examples/loss_optimizer_step.py`
- 退出码：0
- 完整输出：`reports/logs/loss_optimizer_step.log`

```text
changed=True
PASS
```

## nn-module-forward

- 状态：`local`
- 命令：`python3 examples/nn_module_forward.py`
- 退出码：0
- 完整输出：`reports/logs/nn_module_forward.log`

```text
torch.Size([4, 2])
PASS
```

## no-grad-inference

- 状态：`local`
- 命令：`python3 examples/no_grad_inference.py`
- 退出码：0
- 完整输出：`reports/logs/no_grad_inference.log`

```text
requires_grad=False
PASS
```

## save-load-state-dict

- 状态：`local`
- 命令：`python3 examples/save_load_state_dict.py`
- 退出码：0
- 完整输出：`reports/logs/save_load_state_dict.log`

```text
equal=True
PASS
```

## tensor-basics-ops

- 状态：`local`
- 命令：`python3 examples/tensor_basics_ops.py`
- 退出码：0
- 完整输出：`reports/logs/tensor_basics_ops.log`

```text
torch.Size([2, 3])
PASS
```

## tiny-train-loop-cpu

- 状态：`local`
- 命令：`python3 examples/tiny_train_loop_cpu.py`
- 退出码：0
- 完整输出：`reports/logs/tiny_train_loop_cpu.log`

```text
loss_start=1.7178 loss_end=0.0046
PASS
```
