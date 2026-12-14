# VERIFY：asyncio Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `asyncio`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **10/10 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| as-completed-stream | local | 0 |
| async-stream-chunks | local | 0 |
| cancel-task-cleanup | local | 0 |
| event-ready-signal | local | 0 |
| gather-llm-fanout | local | 0 |
| gather-return-exceptions | local | 0 |
| queue-producer-consumer | local | 0 |
| run-in-executor-cpu | local | 0 |
| semaphore-rate-limit | local | 0 |
| wait-for-timeout | local | 0 |

## as-completed-stream

- 状态：`local`
- 命令：`python3 examples/as_completed_stream.py`
- 退出码：0
- 完整输出：`reports/logs/as_completed_stream.log`

```text
完成: fast
完成: mid
完成: slow
顺序: ['fast', 'mid', 'slow']
PASS
```

## async-stream-chunks

- 状态：`local`
- 命令：`python3 examples/async_stream_chunks.py`
- 退出码：0
- 完整输出：`reports/logs/async_stream_chunks.log`

```text
chunk: 'Hel'
chunk: 'lo'
chunk: ', '
chunk: 'Agent'
chunk: '!'
全文: Hello, Agent!
PASS
```

## cancel-task-cleanup

- 状态：`local`
- 命令：`python3 examples/cancel_task_cleanup.py`
- 退出码：0
- 完整输出：`reports/logs/cancel_task_cleanup.log`

```text
任务被取消，已清理
await 侧也看到 CancelledError
PASS
```

## event-ready-signal

- 状态：`local`
- 命令：`python3 examples/event_ready_signal.py`
- 退出码：0
- 完整输出：`reports/logs/event_ready_signal.log`

```text
等待就绪…
客户端就绪
批量结果: ['ok1', 'ok2']
PASS
```

## gather-llm-fanout

- 状态：`local`
- 命令：`python3 examples/gather_llm_fanout.py`
- 退出码：0
- 完整输出：`reports/logs/gather_llm_fanout.log`

```text
并发结果数: 5
  {'prompt': 'Q0', 'answer': 'echo:Q0', 'chars': 2}
  {'prompt': 'Q1', 'answer': 'echo:Q1', 'chars': 2}
  {'prompt': 'Q2', 'answer': 'echo:Q2', 'chars': 2}
  {'prompt': 'Q3', 'answer': 'echo:Q3', 'chars': 2}
  {'prompt': 'Q4', 'answer': 'echo:Q4', 'chars': 2}
耗时约 0.051s（串行约 0.25s）
PASS
```

## gather-return-exceptions

- 状态：`local`
- 命令：`python3 examples/gather_return_exceptions.py`
- 退出码：0
- 完整输出：`reports/logs/gather_return_exceptions.log`

```text
原始结果:
  str search:ok
  ValueError tool failed
  str calc:ok
PASS
```

## queue-producer-consumer

- 状态：`local`
- 命令：`python3 examples/queue_producer_consumer.py`
- 退出码：0
- 完整输出：`reports/logs/queue_producer_consumer.log`

```text
生产: a
生产: b
生产: c
消费: ans:a
消费: ans:b
消费: ans:c
产出: ['ans:a', 'ans:b', 'ans:c']
PASS
```

## run-in-executor-cpu

- 状态：`local`
- 命令：`python3 examples/run_in_executor_cpu.py`
- 退出码：0
- 完整输出：`reports/logs/run_in_executor_cpu.log`

```text
token 近似: 4 tick: True 耗时 0.022s
PASS
```

## semaphore-rate-limit

- 状态：`local`
- 命令：`python3 examples/semaphore_rate_limit.py`
- 退出码：0
- 完整输出：`reports/logs/semaphore_rate_limit.log`

```text
start #0 并发=1
  start #1 并发=2
  start #2 并发=1
  start #3 并发=2
  start #4 并发=1
  start #5 并发=2
完成顺序 ids: [0, 1, 2, 3, 4, 5]
峰值并发: 2
PASS
```

## wait-for-timeout

- 状态：`local`
- 命令：`python3 examples/wait_for_timeout.py`
- 退出码：0
- 完整输出：`reports/logs/wait_for_timeout.log`

```text
捕获 TimeoutError（预期）
短调用结果: ok
PASS
```
