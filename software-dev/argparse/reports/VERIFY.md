# VERIFY：argparse Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：仅标准库 argparse
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| argument-defaults-help | local | 0 |
| choices-type-int | local | 0 |
| custom-action-append-kv | local | 0 |
| defaults-from-env | local | 0 |
| mutually-exclusive-group | local | 0 |
| nargs-plus-files | local | 0 |
| parse-known-args-extra | local | 0 |
| positional-and-optional | local | 0 |
| subcommands-dispatch | local | 0 |
| type-path-exists | local | 0 |

## argument-defaults-help

- 状态：`local`
- 命令：`python3 examples/argument_defaults_help.py`
- 退出码：0
- 完整输出：`reports/logs/argument_defaults_help.log`

```text
usage: fmt [-h] [--retries RETRIES] [--host HOST]
has_defaults=True
PASS
```

## choices-type-int

- 状态：`local`
- 命令：`python3 examples/choices_type_int.py`
- 退出码：0
- 完整输出：`reports/logs/choices_type_int.log`

```text
level=warn workers=4
PASS
```

## custom-action-append-kv

- 状态：`local`
- 命令：`python3 examples/custom_action_append_kv.py`
- 退出码：0
- 完整输出：`reports/logs/custom_action_append_kv.log`

```text
defines={'a': '1', 'b': '2'}
PASS
```

## defaults-from-env

- 状态：`local`
- 命令：`python3 examples/defaults_from_env.py`
- 退出码：0
- 完整输出：`reports/logs/defaults_from_env.log`

```text
token=secret-1 region=us override=override
PASS
```

## mutually-exclusive-group

- 状态：`local`
- 命令：`python3 examples/mutually_exclusive_group.py`
- 退出码：0
- 完整输出：`reports/logs/mutually_exclusive_group.log`

```text
json=True plain=False
PASS
```

## nargs-plus-files

- 状态：`local`
- 命令：`python3 examples/nargs_plus_files.py`
- 退出码：0
- 完整输出：`reports/logs/nargs_plus_files.log`

```text
files=['a.txt', 'b.txt'] verbose=True
PASS
```

## parse-known-args-extra

- 状态：`local`
- 命令：`python3 examples/parse_known_args_extra.py`
- 退出码：0
- 完整输出：`reports/logs/parse_known_args_extra.log`

```text
mode=safe unknown=['--extra', '1', 'file.bin']
PASS
```

## positional-and-optional

- 状态：`local`
- 命令：`python3 examples/positional_and_optional.py`
- 退出码：0
- 完整输出：`reports/logs/positional_and_optional.log`

```text
name=Ada count=3
PASS
```

## subcommands-dispatch

- 状态：`local`
- 命令：`python3 examples/subcommands_dispatch.py`
- 退出码：0
- 完整输出：`reports/logs/subcommands_dispatch.log`

```text
add=add:alpha remove=remove:alpha
PASS
```

## type-path-exists

- 状态：`local`
- 命令：`python3 examples/type_path_exists.py`
- 退出码：0
- 完整输出：`reports/logs/type_path_exists.log`

```text
config=app.json out=result.txt
PASS
```
