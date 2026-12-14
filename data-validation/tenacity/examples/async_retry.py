"""异步重试：@retry 装饰 async def、AsyncRetrying 代码块，睡眠是异步的（不阻塞事件循环）。"""

import asyncio

from tenacity import (
    AsyncRetrying,
    RetryError,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_fixed,
)

calls = {"n": 0}


@retry(stop=stop_after_attempt(4), wait=wait_fixed(0.05), retry=retry_if_exception_type(TimeoutError))
async def async_fetch(name: str) -> str:
    calls["n"] += 1
    await asyncio.sleep(0)  # 模拟 await 点
    if calls["n"] < 3:
        raise TimeoutError(f"{name} 超时")
    return f"{name}: ok"


async def heartbeat(stop_event: asyncio.Event, ticks: list[int]) -> None:
    """重试期间事件循环仍可调度其他协程。"""
    while not stop_event.is_set():
        ticks.append(1)
        await asyncio.sleep(0.01)


async def main() -> None:
    print("== @retry 装饰 async def，同时后台协程继续运行 ==")
    stop_event = asyncio.Event()
    ticks: list[int] = []
    hb = asyncio.create_task(heartbeat(stop_event, ticks))
    result = await async_fetch("job-1")
    stop_event.set()
    await hb
    print("结果:", result, "| 调用次数:", calls["n"], "| 重试等待期间后台心跳次数 >= 2:", len(ticks) >= 2)
    assert result == "job-1: ok" and calls["n"] == 3 and len(ticks) >= 2

    print("== AsyncRetrying 代码块 ==")
    attempts = 0
    try:
        async for attempt in AsyncRetrying(stop=stop_after_attempt(3), wait=wait_fixed(0.01)):
            with attempt:
                attempts += 1
                print(f"  代码块第 {attempts} 次")
                raise RuntimeError("块内失败")
    except RetryError as exc:
        print("放弃:", repr(exc.last_attempt.exception()), "次数", attempts)
        assert attempts == 3

    print("== 并发多个任务各自重试 ==")
    counters: dict[str, int] = {}

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(0.01))
    async def task(name: str) -> str:
        counters[name] = counters.get(name, 0) + 1
        if counters[name] < 2:
            raise ConnectionError(name)
        return name

    out = await asyncio.gather(*(task(f"t{i}") for i in range(5)))
    print("全部完成:", out, "每个任务调用次数:", sorted(counters.values()))
    assert counters and all(v == 2 for v in counters.values())
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
