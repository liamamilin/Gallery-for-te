# VERIFY：contextlib Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| callback-on-exit | local | 0 |
| chdir-temp-dir | local | 0 |
| closing-filelike | local | 0 |
| contextmanager-decorator | local | 0 |
| exitstack-dynamic | local | 0 |
| nested-resources | local | 0 |
| nullcontext-optional | local | 0 |
| redirect-stdout | local | 0 |
| suppress-exceptions | local | 0 |

## callback-on-exit

- 状态：`local`
- 命令：`python3 examples/callback_on_exit.py`
- 退出码：0
- 完整输出：`reports/logs/callback_on_exit.log`

```text
['late', 'early']
PASS
```

## chdir-temp-dir

- 状态：`local`
- 命令：`python3 examples/chdir_temp_dir.py`
- 退出码：0
- 完整输出：`reports/logs/chdir_temp_dir.log`

```text
restored=True
PASS
```

## closing-filelike

- 状态：`local`
- 命令：`python3 examples/closing_filelike.py`
- 退出码：0
- 完整输出：`reports/logs/closing_filelike.log`

```text
closed=True
PASS
```

## contextmanager-decorator

- 状态：`local`
- 命令：`python3 examples/contextmanager_decorator.py`
- 退出码：0
- 完整输出：`reports/logs/contextmanager_decorator.log`

```text
['enter', 'body', 'exit']
PASS
```

## exitstack-dynamic

- 状态：`local`
- 命令：`python3 examples/exitstack_dynamic.py`
- 退出码：0
- 完整输出：`reports/logs/exitstack_dynamic.log`

```text
closes=['b', 'a']
PASS
```

## nested-resources

- 状态：`local`
- 命令：`python3 examples/nested_resources.py`
- 退出码：0
- 完整输出：`reports/logs/nested_resources.log`

```text
['in-a', 'in-b', 'out-b', 'out-a']
PASS
```

## nullcontext-optional

- 状态：`local`
- 命令：`python3 examples/nullcontext_optional.py`
- 退出码：0
- 完整输出：`reports/logs/nullcontext_optional.log`

```text
ok
PASS
```

## redirect-stdout

- 状态：`local`
- 命令：`python3 examples/redirect_stdout.py`
- 退出码：0
- 完整输出：`reports/logs/redirect_stdout.log`

```text
hello
PASS
```

## suppress-exceptions

- 状态：`local`
- 命令：`python3 examples/suppress_exceptions.py`
- 退出码：0
- 完整输出：`reports/logs/suppress_exceptions.log`

```text
continued
PASS
```
