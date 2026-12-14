"""用 Semaphore 限制同时进行的模拟 API 调用数（如最多 2 路）。"""
import asyncio


async def call_api(sem: asyncio.Semaphore, i: int, active: list) -> int:
    async with sem:
        active[0] += 1
        peak = active[0]
        active[1] = max(active[1], peak)
        print(f"  start #{i} 并发={peak}")
        await asyncio.sleep(0.04)
        active[0] -= 1
        return i


async def main() -> None:
    sem = asyncio.Semaphore(2)
    active = [0, 0]  # current, peak
    ids = await asyncio.gather(*(call_api(sem, i, active) for i in range(6)))
    print("完成顺序 ids:", ids)
    print("峰值并发:", active[1])
    assert sorted(ids) == list(range(6))
    assert active[1] <= 2
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
