# VERIFY：multiprocessing Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 批量：**9/9 passed**
- 状态：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| imap-unordered | local | 0 |
| manager-dict | local | 0 |
| pipe-bidirectional | local | 0 |
| pool-starmap | local | 0 |
| process-pool-map | local | 0 |
| process-start-join | local | 0 |
| process-timeout-kill | local | 0 |
| queue-ipc | local | 0 |
| shared-value-lock | local | 0 |

## imap-unordered

- 状态：`local`
- 命令：`python3 examples/imap_unordered.py`
- 退出码：0
- 日志：`reports/logs/imap_unordered.log`

```text
got={0, 1, 4}
PASS
```

## manager-dict

- 状态：`local`
- 命令：`python3 examples/manager_dict.py`
- 退出码：0
- 日志：`reports/logs/manager_dict.log`

```text
keys=['w0', 'w1', 'w2']
PASS
```

## pipe-bidirectional

- 状态：`local`
- 命令：`python3 examples/pipe_bidirectional.py`
- 退出码：0
- 日志：`reports/logs/pipe_bidirectional.log`

```text
resp=echo:ping
PASS
```

## pool-starmap

- 状态：`local`
- 命令：`python3 examples/pool_starmap.py`
- 退出码：0
- 日志：`reports/logs/pool_starmap.log`

```text
[3, 7, 11]
PASS
```

## process-pool-map

- 状态：`local`
- 命令：`python3 examples/process_pool_map.py`
- 退出码：0
- 日志：`reports/logs/process_pool_map.log`

```text
[0, 1, 4, 9, 16]
PASS
```

## process-start-join

- 状态：`local`
- 命令：`python3 examples/process_start_join.py`
- 退出码：0
- 日志：`reports/logs/process_start_join.log`

```text
child sum=285
PASS
```

## process-timeout-kill

- 状态：`local`
- 命令：`python3 examples/process_timeout_kill.py`
- 退出码：0
- 日志：`reports/logs/process_timeout_kill.log`

```text
alive=False exitcode=-15
PASS
```

## queue-ipc

- 状态：`local`
- 命令：`python3 examples/queue_ipc.py`
- 退出码：0
- 日志：`reports/logs/queue_ipc.log`

```text
acks=['ACK:a', 'ACK:b', 'ACK:c']
PASS
```

## shared-value-lock

- 状态：`local`
- 命令：`python3 examples/shared_value_lock.py`
- 退出码：0
- 日志：`reports/logs/shared_value_lock.log`

```text
counter=400
PASS
```
