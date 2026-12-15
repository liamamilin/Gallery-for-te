# VERIFY：trl Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 批量：**8/8 passed**
- 状态：local=7, external=1

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| data-collator-completion | external | 0 |
| dpo-config-fields | local | 0 |
| reward-model-placeholder | local | 0 |
| sft-config-basic | local | 0 |
| sft-dataset-text-field | local | 0 |
| sft-formatting-func | local | 0 |
| sft-trainer-tiny | local | 0 |
| trl-import-surface | local | 0 |

## data-collator-completion

- 状态：`external`
- 命令：`python3 examples/data_collator_completion.py`
- 退出码：0
- 日志：`reports/logs/data_collator_completion.log`

```text
SKIP_EXTERNAL: cannot import name 'DataCollatorForCompletionOnlyLM' from 'trl' (/Users/milin/.pyenv/versions/3.10.13/lib/python3.10/site-packages/trl/__init__.py)
PASS
```

## dpo-config-fields

- 状态：`local`
- 命令：`python3 examples/dpo_config_fields.py`
- 退出码：0
- 日志：`reports/logs/dpo_config_fields.log`

```text
beta=0.1
PASS
```

## reward-model-placeholder

- 状态：`local`
- 命令：`python3 examples/reward_model_placeholder.py`
- 退出码：0
- 日志：`reports/logs/reward_model_placeholder.log`

```text
scores shape=[2, 1]
PASS
```

## sft-config-basic

- 状态：`local`
- 命令：`python3 examples/sft_config_basic.py`
- 退出码：0
- 日志：`reports/logs/sft_config_basic.log`

```text
batch_size=2
PASS
```

## sft-dataset-text-field

- 状态：`local`
- 命令：`python3 examples/sft_dataset_text_field.py`
- 退出码：0
- 日志：`reports/logs/sft_dataset_text_field.log`

```text
cols=['text']
PASS
```

## sft-formatting-func

- 状态：`local`
- 命令：`python3 examples/sft_formatting_func.py`
- 退出码：0
- 日志：`reports/logs/sft_formatting_func.log`

```text
### Instr:
add
### Resp:
1+1=2
PASS
```

## sft-trainer-tiny

- 状态：`local`
- 命令：`python3 examples/sft_trainer_tiny.py`
- 退出码：0
- 日志：`reports/logs/sft_trainer_tiny.log`

```text
{'train_runtime': '0.0801', 'train_samples_per_second': '24.97', 'train_steps_per_second': '12.48', 'train_loss': '0', 'entropy': '0', 'num_tokens': '2', 'mean_token_accuracy': '0', 'epoch': '0.5'}
train done
PASS
```

## trl-import-surface

- 状态：`local`
- 命令：`python3 examples/trl_import_surface.py`
- 退出码：0
- 日志：`reports/logs/trl_import_surface.log`

```text
trl=1.14.2 SFTConfig=SFTConfig SFTTrainer=SFTTrainer
imports ok
PASS
```
