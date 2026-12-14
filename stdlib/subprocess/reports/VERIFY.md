# VERIFY：subprocess Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `subprocess`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| check-called-process-error | local | 0 |
| check-output-bytes | local | 0 |
| cwd-workspace | local | 0 |
| env-override | local | 0 |
| list-args-no-shell | local | 0 |
| run-capture-output | local | 0 |
| stderr-stdout-separate | local | 0 |
| stdin-pipe-text | local | 0 |
| timeout-kill | local | 0 |

## check-called-process-error

- 状态：`local`
- 命令：`python3 examples/check_called_process_error.py`
- 退出码：0
- 完整输出：`reports/logs/check_called_process_error.log`

```text
returncode: 3
stderr: boom
PASS
```

## check-output-bytes

- 状态：`local`
- 命令：`python3 examples/check_output_bytes.py`
- 退出码：0
- 完整输出：`reports/logs/check_output_bytes.log`

```text
bytes: b'ABC\n'
text: xyz
PASS
```

## cwd-workspace

- 状态：`local`
- 命令：`python3 examples/cwd_workspace.py`
- 退出码：0
- 完整输出：`reports/logs/cwd_workspace.log`

```text
读到: here
PASS
```

## env-override

- 状态：`local`
- 命令：`python3 examples/env_override.py`
- 退出码：0
- 完整输出：`reports/logs/env_override.log`

```text
子进程看到: dry-run
PASS
```

## list-args-no-shell

- 状态：`local`
- 命令：`python3 examples/list_args_no_shell.py`
- 退出码：0
- 完整输出：`reports/logs/list_args_no_shell.log`

```text
回显参数: file; rm -rf /
PASS
```

## run-capture-output

- 状态：`local`
- 命令：`python3 examples/run_capture_output.py`
- 退出码：0
- 完整输出：`reports/logs/run_capture_output.log`

```text
returncode: 0
stdout: tool-ok
PASS
```

## stderr-stdout-separate

- 状态：`local`
- 命令：`python3 examples/stderr_stdout_separate.py`
- 退出码：0
- 完整输出：`reports/logs/stderr_stdout_separate.log`

```text
stdout= OUT stderr= ERR
PASS
```

## stdin-pipe-text

- 状态：`local`
- 命令：`python3 examples/stdin_pipe_text.py`
- 退出码：0
- 完整输出：`reports/logs/stdin_pipe_text.log`

```text
输出: PING
PASS
```

## timeout-kill

- 状态：`local`
- 命令：`python3 examples/timeout_kill.py`
- 退出码：0
- 完整输出：`reports/logs/timeout_kill.log`

```text
超时秒数: 0.2
PASS
```
