# TASKS：用户想用 asyncio 完成的事（LLM Agent 视角）

SCOPE：标准库 asyncio；LLM/HTTP 用本地 sleep 模拟，不访问外网。

## 并发扇出与限流
- ✅ gather 多路模拟 LLM → `gather-llm-fanout`
- ✅ Semaphore 限制并发 → `semaphore-rate-limit`
- ✅ as_completed 按完成顺序 → `as-completed-stream`

## 超时与取消
- ✅ wait_for 超时 → `wait-for-timeout`
- ✅ Task.cancel 清理 → `cancel-task-cleanup`

## 队列与流水线
- ✅ Queue 生产消费 → `queue-producer-consumer`
- ✅ Event 就绪信号 → `event-ready-signal`

## 阻塞桥接与流式
- ✅ run_in_executor CPU → `run-in-executor-cpu`
- ✅ async for 流式 chunk → `async-stream-chunks`

## 错误汇聚
- ✅ return_exceptions 部分失败 → `gather-return-exceptions`

## 本轮未覆盖（记录）
- ⬜ TaskGroup / ExceptionGroup（需 3.11+）
- ⬜ 真实 httpx/aiohttp 外网
- ⬜ Windows Proactor 特殊差异

调研日期：2026-12-14
