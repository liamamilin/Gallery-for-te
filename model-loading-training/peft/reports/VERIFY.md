# VERIFY：peft Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| disable-adapter | local | 0 |
| load-adapter | local | 0 |
| lora-config-attach | local | 0 |
| lora-target-modules | local | 0 |
| merge-and-unload | local | 0 |
| peft-model-state-dict | local | 0 |
| print-trainable-params | local | 0 |
| save-adapter | local | 0 |

## disable-adapter

- 状态：`local`
- 命令：`python3 examples/disable_adapter.py`
- 退出码：0
- 完整输出：`reports/logs/disable_adapter.log`

```text
disabled ok
PASS
```

## load-adapter

- 状态：`local`
- 命令：`python3 examples/load_adapter.py`
- 退出码：0
- 完整输出：`reports/logs/load_adapter.log`

```text
loaded ok
PASS
```

## lora-config-attach

- 状态：`local`
- 命令：`python3 examples/lora_config_attach.py`
- 退出码：0
- 完整输出：`reports/logs/lora_config_attach.log`

```text
ok forward
PASS
```

## lora-target-modules

- 状态：`local`
- 命令：`python3 examples/lora_target_modules.py`
- 退出码：0
- 完整输出：`reports/logs/lora_target_modules.log`

```text
has_lora=True
PASS
```

## merge-and-unload

- 状态：`local`
- 命令：`python3 examples/merge_and_unload.py`
- 退出码：0
- 完整输出：`reports/logs/merge_and_unload.log`

```text
merged
PASS
```

## peft-model-state-dict

- 状态：`local`
- 命令：`python3 examples/peft_model_state_dict.py`
- 退出码：0
- 完整输出：`reports/logs/peft_model_state_dict.log`

```text
keys=4
PASS
```

## print-trainable-params

- 状态：`local`
- 命令：`python3 examples/print_trainable_params.py`
- 退出码：0
- 完整输出：`reports/logs/print_trainable_params.log`

```text
trainable params: 512 || all params: 20,896 || trainable%: 2.4502
trainable=512 total=20896
PASS
```

## save-adapter

- 状态：`local`
- 命令：`python3 examples/save_adapter.py`
- 退出码：0
- 完整输出：`reports/logs/save_adapter.log`

```text
['adapter_model.safetensors', 'README.md', 'adapter_config.json']
saved
PASS
```
