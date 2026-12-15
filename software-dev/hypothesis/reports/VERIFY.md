# VERIFY：hypothesis Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：hypothesis（requirements.txt）
- 网络：案例不访问外网（build 隔离构建可能使用本地已缓存 wheel）
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| assume-precondition | local | 0 |
| composite-strategy | local | 0 |
| example-decorator | local | 0 |
| find-satisfying | local | 0 |
| given-integers | local | 0 |
| given-text-lists | local | 0 |
| note-debug | local | 0 |
| settings-max-examples | local | 0 |
| stateful-counter | local | 0 |
| unittest-style-runner | local | 0 |

## assume-precondition

- 状态：`local`
- 命令：`python3 examples/assume_precondition.py`
- 退出码：0
- 完整输出：`reports/logs/assume_precondition.log`

```text
assume ok
PASS
```

## composite-strategy

- 状态：`local`
- 命令：`python3 examples/composite_strategy.py`
- 退出码：0
- 完整输出：`reports/logs/composite_strategy.log`

```text
composite ok
PASS
```

## example-decorator

- 状态：`local`
- 命令：`python3 examples/example_decorator.py`
- 退出码：0
- 完整输出：`reports/logs/example_decorator.log`

```text
example ok
PASS
```

## find-satisfying

- 状态：`local`
- 命令：`python3 examples/find_satisfying.py`
- 退出码：0
- 完整输出：`reports/logs/find_satisfying.log`

```text
found even 0
PASS
```

## given-integers

- 状态：`local`
- 命令：`python3 examples/given_integers.py`
- 退出码：0
- 完整输出：`reports/logs/given_integers.log`

```text
examples_run ok
PASS
```

## given-text-lists

- 状态：`local`
- 命令：`python3 examples/given_text_lists.py`
- 退出码：0
- 完整输出：`reports/logs/given_text_lists.log`

```text
lists+text ok
PASS
```

## note-debug

- 状态：`local`
- 命令：`python3 examples/note_debug.py`
- 退出码：0
- 完整输出：`reports/logs/note_debug.log`

```text
note ok
PASS
```

## settings-max-examples

- 状态：`local`
- 命令：`python3 examples/settings_max_examples.py`
- 退出码：0
- 完整输出：`reports/logs/settings_max_examples.log`

```text
max_examples=20 ok
PASS
```

## stateful-counter

- 状态：`local`
- 命令：`python3 examples/stateful_counter.py`
- 退出码：0
- 完整输出：`reports/logs/stateful_counter.log`

```text
stateful ok
PASS
```

## unittest-style-runner

- 状态：`local`
- 命令：`python3 examples/unittest_style_runner.py`
- 退出码：0
- 完整输出：`reports/logs/unittest_style_runner.log`

```text
runner 1/1
PASS
```
