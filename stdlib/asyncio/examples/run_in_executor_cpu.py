"""run_in_executor：把 CPU 密集分词统计放到默认线程池，避免阻塞事件循环。"""
import asyncio
import time


def cpu_count_tokens(text: str) -> int:
    # 故意忙等模拟 CPU
    n = 0
    for _ in range(80_000):
        n += len(text.split())
    return n // 80_000


async def main() -> None:
    loop = asyncio.get_running_loop()
    t0 = time.perf_counter()
    # 并发跑两个 CPU 任务 + 一个 sleep，证明事件循环仍可推进
    marker = {"tick": False}

    async def ticker() -> None:
        await asyncio.sleep(0.01)
        marker["tick"] = True

    counts, _ = await asyncio.gather(
        loop.run_in_executor(None, cpu_count_tokens, "hello world from agent"),
        ticker(),
    )
    elapsed = time.perf_counter() - t0
    print("token 近似:", counts, "tick:", marker["tick"], f"耗时 {elapsed:.3f}s")
    assert counts == 4
    assert marker["tick"] is True
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
