"""取消长时间任务：CancelledError 在 finally 中做清理。"""
import asyncio


cleaned = {"n": 0}


async def long_work() -> None:
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        cleaned["n"] += 1
        print("任务被取消，已清理")
        raise


async def main() -> None:
    task = asyncio.create_task(long_work())
    await asyncio.sleep(0.02)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("await 侧也看到 CancelledError")
    assert cleaned["n"] == 1
    assert task.cancelled()
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
