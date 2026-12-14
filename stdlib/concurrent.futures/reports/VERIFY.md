# VERIFY：concurrent.futures Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `concurrent.futures`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| as-completed-progress | local | 0 |
| executor-reuse | local | 0 |
| future-exception-propagate | local | 0 |
| future-timeout | local | 0 |
| process-pool-cpu-map | local | 0 |
| process-pool-submit | local | 0 |
| thread-pool-io-fanout | local | 0 |
| thread-pool-map | local | 0 |
| wait-first-completed | local | 0 |

## as-completed-progress

- 状态：`local`
- 命令：`python3 examples/as_completed_progress.py`
- 退出码：0
- 完整输出：`reports/logs/as_completed_progress.log`

```text
进度 1/6 -> 1
进度 2/6 -> 0
进度 3/6 -> 4
进度 4/6 -> 9
进度 5/6 -> 16
进度 6/6 -> 25
PASS
```

## executor-reuse

- 状态：`local`
- 命令：`python3 examples/executor_reuse.py`
- 退出码：0
- 完整输出：`reports/logs/executor_reuse.log`

```text
[2, 4, 6] [8, 10]
PASS
```

## future-exception-propagate

- 状态：`local`
- 命令：`python3 examples/future_exception_propagate.py`
- 退出码：0
- 完整输出：`reports/logs/future_exception_propagate.log`

```text
捕获: tool crashed
PASS
```

## future-timeout

- 状态：`local`
- 命令：`python3 examples/future_timeout.py`
- 退出码：0
- 完整输出：`reports/logs/future_timeout.log`

```text
捕获 TimeoutError（预期）
PASS
```

## process-pool-cpu-map

- 状态：`local`
- 命令：`python3 examples/process_pool_cpu_map.py`
- 退出码：0
- 完整输出：`reports/logs/process_pool_cpu_map.log`

```text
counts: [10000, 10000, 16000, 6000]
PASS
```

## process-pool-submit

- 状态：`local`
- 命令：`python3 examples/process_pool_submit.py`
- 退出码：0
- 完整输出：`reports/logs/process_pool_submit.log`

```text
[{'q': 'ai', 'doc': 'AI agent', 'score': 2}, {'q': 'rag', 'doc': 'vector rag', 'score': 3}, {'q': 'tool', 'doc': 'tool call', 'score': 3}]
PASS
```

## thread-pool-io-fanout

- 状态：`local`
- 命令：`python3 examples/thread_pool_io_fanout.py`
- 退出码：0
- 完整输出：`reports/logs/thread_pool_io_fanout.log`

```text
结果数: 8 耗时 0.163s
PASS
```

## thread-pool-map

- 状态：`local`
- 命令：`python3 examples/thread_pool_map.py`
- 退出码：0
- 完整输出：`reports/logs/thread_pool_map.log`

```text
['hello', 'world', 'agent']
PASS
```

## wait-first-completed

- 状态：`local`
- 命令：`python3 examples/wait_first_completed.py`
- 退出码：0
- 完整输出：`reports/logs/wait_first_completed.log`

```text
先完成: worker-0
未完成数: 2
PASS
```
