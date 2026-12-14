# VERIFY：threading Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| barrier-sync | local | 0 |
| condition-producer-consumer | local | 0 |
| event-wait-set | local | 0 |
| lock-critical-section | local | 0 |
| rlock-reentrant | local | 0 |
| semaphore-limit | local | 0 |
| thread-local-storage | local | 0 |
| thread-start-join | local | 0 |
| timer-delay | local | 0 |

## barrier-sync

- 状态：`local`
- 命令：`python3 examples/barrier_sync.py`
- 退出码：0
- 完整输出：`reports/logs/barrier_sync.log`

```text
passed=3
PASS
```

## condition-producer-consumer

- 状态：`local`
- 命令：`python3 examples/condition_producer_consumer.py`
- 退出码：0
- 完整输出：`reports/logs/condition_producer_consumer.log`

```text
got=['a', 'b']
PASS
```

## event-wait-set

- 状态：`local`
- 命令：`python3 examples/event_wait_set.py`
- 退出码：0
- 完整输出：`reports/logs/event_wait_set.log`

```text
order=['set', 'work']
PASS
```

## lock-critical-section

- 状态：`local`
- 命令：`python3 examples/lock_critical_section.py`
- 退出码：0
- 完整输出：`reports/logs/lock_critical_section.log`

```text
counter=1000
PASS
```

## rlock-reentrant

- 状态：`local`
- 命令：`python3 examples/rlock_reentrant.py`
- 退出码：0
- 完整输出：`reports/logs/rlock_reentrant.log`

```text
value=3
PASS
```

## semaphore-limit

- 状态：`local`
- 命令：`python3 examples/semaphore_limit.py`
- 退出码：0
- 完整输出：`reports/logs/semaphore_limit.log`

```text
peak=2
PASS
```

## thread-local-storage

- 状态：`local`
- 命令：`python3 examples/thread_local_storage.py`
- 退出码：0
- 完整输出：`reports/logs/thread_local_storage.log`

```text
vals={'A': 1, 'B': 2}
PASS
```

## thread-start-join

- 状态：`local`
- 命令：`python3 examples/thread_start_join.py`
- 退出码：0
- 完整输出：`reports/logs/thread_start_join.log`

```text
out=[42]
PASS
```

## timer-delay

- 状态：`local`
- 命令：`python3 examples/timer_delay.py`
- 退出码：0
- 完整输出：`reports/logs/timer_delay.log`

```text
flags=['tick']
PASS
```
