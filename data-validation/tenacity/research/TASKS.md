# TASKS：用户想用 tenacity 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

SCOPE：tenacity 本身提供的重试策略与钩子；HTTP/LLM 场景用标准库本机服务或本地 Fake 客户端演示组合用法，不依赖外网与真实模型 API。

## 何时停、等多久
- ✅ 固定次数后放弃（成功 / 耗尽 RetryError）→ `fixed-attempts-basic`
- ✅ 指数退避（可注入 sleep 观察等待序列）→ `exponential-backoff`
- ✅ stop | wait | retry 组合（含 stop_after_delay、wait + jitter）→ `stop-wait-combo`
- ⬜ 独立展示 `wait_chain` 分段等待
- ⬜ `stop_when_event_set`（线程事件取消重试）
- ⬜ 仅 `wait_random` / `wait_fixed` 的最小独立入口（已在组合案例中出现）

## 重试什么
- ✅ 只对特定异常重试 / 排除某类异常 → `specific-exceptions`
- ✅ 按返回值重试、`TryAgain`、耗尽兜底 → `retry-on-result`
- ⬜ `retry_if_exception_message` / `retry_if_not_exception_message`
- ⬜ `retry_all` / 复杂谓词组合的独立案例（组合已在 stop-wait-combo）

## 回调、日志与失败收尾
- ✅ before / after / before_sleep 与自定义回调 → `before-after-logging`
- ✅ 默认 RetryError vs `reraise=True` vs `retry_error_callback` → `reraise-behavior`
- ⬜ 自定义 `retry_error_cls`

## 异步与代码块
- ✅ asyncio：`@retry` 装饰协程 + `AsyncRetrying` → `async-retry`
- ✅ `for attempt in Retrying` 代码块重试 → `retry-code-block`
- ⬜ Tornado / Trio / curio 自定义 sleep（生态小众，本轮不收）

## HTTP 与 LLM 抖动场景
- ✅ 本机真实 HTTP：503→503→200；404 不重试 → `http-local-server-flaky`
- ✅ 遵守 Retry-After（`wait_exception`）→ `http-retry-after`
- ✅ 模拟 LLM 限流/超时后成功（含 jitter）→ `llm-rate-limit-mock`（mock）
- ✅ 模拟 LLM 输出格式不合格并反馈错误 → `llm-invalid-output-retry`（mock）
- ⬜ 真实云厂商 / OpenAI 等外网端到端（需 Key，本轮不做）

## 通用操作
- ✅ `statistics` 与 `retry_with` 运行时改策略 → `statistics-retry-with`
- ⬜ 完全自定义 stop/wait/retry 回调函数的独立教程案例

## 覆盖结论

核心操作空间（stop/wait/retry、异常与结果过滤、回调、reraise、异步、代码块、统计、本机 HTTP、模拟 LLM）已有独立可运行案例。剩余缺口多为低频 API 或需外部凭据的端到端场景，不影响「第一次用 tenacity 就能跑通典型重试」的目标。
