# VERIFY：logging Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `logging`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| basic-config-console | local | 0 |
| dictconfig-pipeline | local | 0 |
| exception-stack-log | local | 0 |
| extra-fields-user | local | 0 |
| filter-drop-debug-noise | local | 0 |
| json-line-formatter | local | 0 |
| logger-adapter-context | local | 0 |
| named-logger-hierarchy | local | 0 |
| rotating-file-handler | local | 0 |

## basic-config-console

- 状态：`local`
- 命令：`python3 examples/basic_config_console.py`
- 退出码：0
- 完整输出：`reports/logs/basic_config_console.log`

```text
INFO agent: session start
PASS
```

## dictconfig-pipeline

- 状态：`local`
- 命令：`python3 examples/dictconfig_pipeline.py`
- 退出码：0
- 完整输出：`reports/logs/dictconfig_pipeline.log`

```text
INFO configured
PASS
```

## exception-stack-log

- 状态：`local`
- 命令：`python3 examples/exception_stack_log.py`
- 退出码：0
- 完整输出：`reports/logs/exception_stack_log.log`

```text
ERROR tool failed
Traceback (most recent call last):
  File "/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/stdlib/logging/examples/exception_stack_log.py", line 17, in main
    raise ValueError("bad tool args")
ValueError: bad tool args

PASS
```

## extra-fields-user

- 状态：`local`
- 命令：`python3 examples/extra_fields_user.py`
- 退出码：0
- 完整输出：`reports/logs/extra_fields_user.log`

```text
u-9 quota check
PASS
```

## filter-drop-debug-noise

- 状态：`local`
- 命令：`python3 examples/filter_drop_debug_noise.py`
- 退出码：0
- 完整输出：`reports/logs/filter_drop_debug_noise.log`

```text
tool_result ok
PASS
```

## json-line-formatter

- 状态：`local`
- 命令：`python3 examples/json_line_formatter.py`
- 退出码：0
- 完整输出：`reports/logs/json_line_formatter.log`

```text
{"ts": "2026-12-14T11:25:56.877203+00:00", "level": "INFO", "logger": "agent.json", "msg": "llm_call", "trace_id": "t-1"}
PASS
```

## logger-adapter-context

- 状态：`local`
- 命令：`python3 examples/logger_adapter_context.py`
- 退出码：0
- 完整输出：`reports/logs/logger_adapter_context.log`

```text
sess-42 user_msg received
PASS
```

## named-logger-hierarchy

- 状态：`local`
- 命令：`python3 examples/named_logger_hierarchy.py`
- 退出码：0
- 完整输出：`reports/logs/named_logger_hierarchy.log`

```text
agent.tools|tool=search
agent|turn=1
PASS
```

## rotating-file-handler

- 状态：`local`
- 命令：`python3 examples/rotating_file_handler.py`
- 退出码：0
- 完整输出：`reports/logs/rotating_file_handler.log`

```text
files: ['agent.log', 'agent.log.1', 'agent.log.2']
PASS
```
