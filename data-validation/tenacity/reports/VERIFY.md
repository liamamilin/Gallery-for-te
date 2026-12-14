# VERIFY：Tenacity Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（独立 venv `.venv`）
- tenacity：9.2.1
- 网络：案例运行本身不访问外网；HTTP 案例绑定 `127.0.0.1` 临时端口；LLM 案例为本地 Fake
- 运行方式：`.venv/bin/python examples/<id_with_underscores>.py`；批量：`.venv/bin/python scripts/verify_examples.py`
- 机器汇总：`reports/verify_run.json` → **14/14 passed**

## 未覆盖说明

- 未测 Python 3.11+；案例未使用 3.10 以外的语法。
- 前端站点（Vite）未在本轮逐页点检，仅确认 `scripts/build_content.py` 写出 bundle（14 cases, local=12）。
- LLM 两例的「模型」为本地模拟，标记 `mock`，不冒充真实 API。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [fixed-attempts-basic](#fixed-attempts-basic) | basic | local | 0 |
| [exponential-backoff](#exponential-backoff) | basic | local | 0 |
| [stop-wait-combo](#stop-wait-combo) | standard | local | 0 |
| [specific-exceptions](#specific-exceptions) | basic | local | 0 |
| [retry-on-result](#retry-on-result) | standard | local | 0 |
| [before-after-logging](#before-after-logging) | basic | local | 0 |
| [reraise-behavior](#reraise-behavior) | basic | local | 0 |
| [async-retry](#async-retry) | standard | local | 0 |
| [retry-code-block](#retry-code-block) | basic | local | 0 |
| [http-local-server-flaky](#http-local-server-flaky) | standard | local | 0 |
| [http-retry-after](#http-retry-after) | advanced | local | 0 |
| [llm-rate-limit-mock](#llm-rate-limit-mock) | standard | mock | 0 |
| [llm-invalid-output-retry](#llm-invalid-output-retry) | advanced | mock | 0 |
| [statistics-retry-with](#statistics-retry-with) | standard | local | 0 |

## fixed-attempts-basic

- 状态：`local`
- 命令：`.venv/bin/python examples/fixed_attempts_basic.py`
- 退出码：0
- 完整输出：`reports/logs/fixed_attempts_basic.log`

```text
== 第 3 次成功 ==
  调用 #1
  调用 #2
  调用 #3
结果: ok 总调用次数: 3
== 始终失败：3 次后放弃 ==
  调用 #1
  调用 #2
  调用 #3
捕获 RetryError，最后一次异常: ConnectionError('一直失败')
总调用次数: 3
PASS
```

## exponential-backoff

- 状态：`local`
- 命令：`.venv/bin/python examples/exponential_backoff.py`
- 退出码：0
- 完整输出：`reports/logs/exponential_backoff.log`

```text
第 6 次成功
各次重试前的等待秒数: [0.5, 1.0, 2.0, 3.0, 3.0]
PASS
```

## stop-wait-combo

- 状态：`local`
- 命令：`.venv/bin/python examples/stop_wait_combo.py`
- 退出码：0
- 完整输出：`reports/logs/stop_wait_combo.log`

```text
== 异常 + None 混合 ==
  第 1 次调用
  第 2 次调用
  第 3 次调用
第 3 次得到有效结果
== stop_after_delay 先于次数触发 ==
因 stop_after_delay 放弃：远少于 100 次（实际 3 次，随机时序略有差异），耗时 < 1s
PASS
```

## specific-exceptions

- 状态：`local`
- 命令：`.venv/bin/python examples/specific_exceptions.py`
- 退出码：0
- 完整输出：`reports/logs/specific_exceptions.log`

```text
网络错误: data 调用次数 3
ValueError 立即抛出: 参数非法，重试没有意义 调用次数 1
ClientError 不重试，调用次数 1
非 ClientError 都重试: recovered 调用次数 3
PASS
```

## retry-on-result

- 状态：`local`
- 命令：`.venv/bin/python examples/retry_on_result.py`
- 退出码：0
- 完整输出：`reports/logs/retry_on_result.log`

```text
== retry_if_result ==
  轮询 #1 -> None
  轮询 #2 -> ''
  轮询 #3 -> '  '
  轮询 #4 -> 'READY'
最终值: READY
== TryAgain ==
结果: 3 调用次数 3
== retry_error_callback ==
耗尽后返回: False
PASS
```

## before-after-logging

- 状态：`local`
- 命令：`.venv/bin/python examples/before_after_logging.py`
- 退出码：0
- 完整输出：`reports/logs/before_after_logging.log`

```text
== before_log：每次调用之前 ==
INFO | Starting call to '__main__.make_flaky.<locals>.flaky', this is the 1st time calling it.
INFO | Starting call to '__main__.make_flaky.<locals>.flaky', this is the 2nd time calling it.
INFO | Starting call to '__main__.make_flaky.<locals>.flaky', this is the 3rd time calling it.
== after_log：仅在『失败的』尝试之后触发，成功那次不触发 ==
INFO | Finished call to '__main__.make_flaky.<locals>.flaky' after 3.79e-06(s), this was the 1st time calling it.
INFO | Finished call to '__main__.make_flaky.<locals>.flaky' after 3.38e-05(s), this was the 2nd time calling it.
== before_sleep_log：只在即将重试、睡眠之前 ==
WARNING | Retrying __main__.make_flaky.<locals>.flaky in 0 seconds as it raised ConnectionError: 失败 #1.
WARNING | Retrying __main__.make_flaky.<locals>.flaky in 0 seconds as it raised ConnectionError: 失败 #2.
== 自定义回调：读取 retry_state ==
CUSTOM | 第 1 次失败: ConnectionError('失败 #1')，已耗时 0s，准备重试
CUSTOM | 第 2 次失败: ConnectionError('失败 #2')，已耗时 0s，准备重试
PASS
```

（`after_log` 中的耗时浮点每次可能略有不同，行为与末行 `PASS` 稳定。）

## reraise-behavior

- 状态：`local`
- 命令：`.venv/bin/python examples/reraise_behavior.py`
- 退出码：0
- 完整输出：`reports/logs/reraise_behavior.log`

```text
== 默认：包装为 RetryError ==
类型: RetryError
是否 UpstreamError: False
原始异常: UpstreamError('上游挂了')
尝试序号: 3
== reraise=True：直接抛原始异常 ==
类型: UpstreamError | 消息: 上游挂了
== retry_error_callback：返回兜底值，不抛异常 ==
返回: {'fallback': True, 'last_error': '上游挂了'}
PASS
```

## async-retry

- 状态：`local`
- 命令：`.venv/bin/python examples/async_retry.py`
- 退出码：0
- 完整输出：`reports/logs/async_retry.log`

```text
== @retry 装饰 async def，同时后台协程继续运行 ==
结果: job-1: ok | 调用次数: 3 | 重试等待期间后台心跳次数 >= 2: True
== AsyncRetrying 代码块 ==
  代码块第 1 次
  代码块第 2 次
  代码块第 3 次
放弃: RuntimeError('块内失败') 次数 3
== 并发多个任务各自重试 ==
全部完成: ['t0', 't1', 't2', 't3', 't4'] 每个任务调用次数: [2, 2, 2, 2, 2]
PASS
```

## retry-code-block

- 状态：`local`
- 命令：`.venv/bin/python examples/retry_code_block.py`
- 退出码：0
- 完整输出：`reports/logs/retry_code_block.log`

```text
== 代码块第 3 次成功 ==
  尝试 #1
  尝试 #2
  尝试 #3
value = 成功于第 3 次 | log = ['尝试1', '尝试2', '尝试3']
== 只对 OSError 重试，其他异常直接冒泡 ==
KeyError 未被重试: '配置缺失'
== 用 Retrying 实例直接调用函数，参数运行时决定 ==
reraise 后得到原始异常: bad demo | 调用次数 2
PASS
```

## http-local-server-flaky

- 状态：`local`
- 命令：`.venv/bin/python examples/http_local_server_flaky.py`
- 退出码：0
- 完整输出：`reports/logs/http_local_server_flaky.log`

```text
== 503, 503, 200 ==
响应: {'status': 'ok', 'hit': 3} | 服务端收到请求数: 3 | 等待: [0.05, 0.1]
== 404 不重试 ==
HTTPError 404 | 服务端收到请求数: 1
PASS
```

## http-retry-after

- 状态：`local`
- 命令：`.venv/bin/python examples/http_retry_after.py`
- 退出码：0
- 完整输出：`reports/logs/http_retry_after.log`

```text
响应: done | 请求数: 3 | 实际等待(缩放后): [0.1, 0.05]
PASS
```

## llm-rate-limit-mock

- 状态：`mock`（FakeLLM 本地模拟，未调真实模型）
- 命令：`.venv/bin/python examples/llm_rate_limit_mock.py`
- 退出码：0
- 完整输出：`reports/logs/llm_rate_limit_mock.log`

```text
== 429 -> 超时 -> 503 -> 成功 ==
回答: 你好，这是模型回答。 | 调用次数: 4
退避秒数(含 jitter): [0.639, 0.05, 1.1]
== 400 参数错误：不重试 ==
立即抛出: prompt too long | 调用次数: 1
== 一直限流：6 次后放弃，原样抛出 ==
放弃，调用次数: 6
PASS
```

（含 jitter 的等待秒数每次可能不同；调用次数与「400 不重试 / 耗尽放弃」断言稳定。）

## llm-invalid-output-retry

- 状态：`mock`
- 命令：`.venv/bin/python examples/llm_invalid_output_retry.py`
- 退出码：0
- 完整输出：`reports/logs/llm_invalid_output_retry.log`

```text
  第 1 次失败: 不是合法 JSON: Expecting value
  第 2 次失败: 缺少字段: ['age']
最终结果: {'name': '张三', 'age': 30}
调用次数: 3
第 3 次提示末行: 上次错误：缺少字段: ['age']
PASS
```

## statistics-retry-with

- 状态：`local`
- 命令：`.venv/bin/python examples/statistics_retry_with.py`
- 退出码：0
- 完整输出：`reports/logs/statistics_retry_with.log`

```text
== statistics（最近一次调用） ==
attempt_number: 3
keys: ['attempt_number', 'delay_since_first_attempt', 'idle_for', 'start_time']
== 成功路径的 statistics ==
attempt_number: 2
== retry_with：得到一个改了 stop 的新包装函数 ==
新包装函数 attempt_number: 4
== 原函数策略不变 ==
原函数仍为 3 次
PASS
```

## build_content.py

```text
wrote .../site/public/content/bundle.json (14 cases, local=12)
```

（另有 2 个 `mock`：llm-rate-limit-mock、llm-invalid-output-retry。）
