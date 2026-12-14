"""用 as_completed 按完成先后处理结果（先完成先入库）。"""
import asyncio


async def job(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return name


async def main() -> None:
    tasks = [
        asyncio.create_task(job("slow", 0.08)),
        asyncio.create_task(job("fast", 0.02)),
        asyncio.create_task(job("mid", 0.05)),
    ]
    order = []
    for fut in asyncio.as_completed(tasks):
        name = await fut
        order.append(name)
        print("完成:", name)
    print("顺序:", order)
    assert order[0] == "fast"
    assert set(order) == {"slow", "fast", "mid"}
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
