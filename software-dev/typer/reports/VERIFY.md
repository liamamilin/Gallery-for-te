# VERIFY：typer Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：typer（requirements.txt）
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| callback-and-context | local | 0 |
| clirunner-invoke | local | 0 |
| enum-choices | local | 0 |
| exit-codes | local | 0 |
| hello-command | local | 0 |
| multiple-values | local | 0 |
| option-and-argument | local | 0 |
| rich-help-text | local | 0 |
| subcommand-app | local | 0 |
| typer-prompt-default | local | 0 |

## callback-and-context

- 状态：`local`
- 命令：`python3 examples/callback_and_context.py`
- 退出码：0
- 完整输出：`reports/logs/callback_and_context.log`

```text
verbose=True
PASS
```

## clirunner-invoke

- 状态：`local`
- 命令：`python3 examples/clirunner_invoke.py`
- 退出码：0
- 完整输出：`reports/logs/clirunner_invoke.log`

```text
sum=8
PASS
```

## enum-choices

- 状态：`local`
- 命令：`python3 examples/enum_choices.py`
- 退出码：0
- 完整输出：`reports/logs/enum_choices.log`

```text
color=blue
PASS
```

## exit-codes

- 状态：`local`
- 命令：`python3 examples/exit_codes.py`
- 退出码：0
- 完整输出：`reports/logs/exit_codes.log`

```text
good=0 bad=3
PASS
```

## hello-command

- 状态：`local`
- 命令：`python3 examples/hello_command.py`
- 退出码：0
- 完整输出：`reports/logs/hello_command.log`

```text
Hello Ada
PASS
```

## multiple-values

- 状态：`local`
- 命令：`python3 examples/multiple_values.py`
- 退出码：0
- 完整输出：`reports/logs/multiple_values.log`

```text
a,b,c
PASS
```

## option-and-argument

- 状态：`local`
- 命令：`python3 examples/option_and_argument.py`
- 退出码：0
- 完整输出：`reports/logs/option_and_argument.log`

```text
src=in.txt dest=out.bin force=True
PASS
```

## rich-help-text

- 状态：`local`
- 命令：`python3 examples/rich_help_text.py`
- 退出码：0
- 完整输出：`reports/logs/rich_help_text.log`

```text
help_ok=True
PASS
```

## subcommand-app

- 状态：`local`
- 命令：`python3 examples/subcommand_app.py`
- 退出码：0
- 完整输出：`reports/logs/subcommand_app.log`

```text
db-init | migrate=002
PASS
```

## typer-prompt-default

- 状态：`local`
- 命令：`python3 examples/typer_prompt_default.py`
- 退出码：0
- 完整输出：`reports/logs/typer_prompt_default.log`

```text
hi Neo
PASS
```
