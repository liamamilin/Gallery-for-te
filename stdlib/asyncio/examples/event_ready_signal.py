"""asyncio.Event：模型客户端就绪后再启动批量请求。"""
import asyncio


async def warmup(ready: asyncio.Event) -> None:
    await asyncio.sleep(0.03)
    print("客户端就绪")
    ready.set()


async def batch(ready: asyncio.Event) -> list[str]:
    print("等待就绪…")
    await ready.wait()
    return ["ok1", "ok2"]


async def main() -> None:
    ready = asyncio.Event()
    _, results = await asyncio.gather(warmup(ready), batch(ready))
    print("批量结果:", results)
    assert results == ["ok1", "ok2"]
    assert ready.is_set()
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
