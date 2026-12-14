"""asyncio.Queue：生产者写入 prompt，消费者模拟推理并产出。"""
import asyncio


async def producer(q: asyncio.Queue, items: list[str]) -> None:
    for item in items:
        await q.put(item)
        print("生产:", item)
    await q.put(None)  # 哨兵


async def consumer(q: asyncio.Queue, out: list[str]) -> None:
    while True:
        item = await q.get()
        try:
            if item is None:
                return
            await asyncio.sleep(0.01)
            ans = f"ans:{item}"
            out.append(ans)
            print("消费:", ans)
        finally:
            q.task_done()


async def main() -> None:
    q: asyncio.Queue = asyncio.Queue(maxsize=2)
    out: list[str] = []
    await asyncio.gather(producer(q, ["a", "b", "c"]), consumer(q, out))
    print("产出:", out)
    assert out == ["ans:a", "ans:b", "ans:c"]
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
