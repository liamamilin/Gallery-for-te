"""asyncio.wait_for：慢调用超时抛 TimeoutError，并取消底层 Task。"""
import asyncio


async def slow_tool() -> str:
    await asyncio.sleep(1.0)
    return "done"


async def main() -> None:
    try:
        await asyncio.wait_for(slow_tool(), timeout=0.05)
        raise AssertionError("应超时")
    except asyncio.TimeoutError:
        print("捕获 TimeoutError（预期）")
    # 对照：足够超时则成功
    result = await asyncio.wait_for(asyncio.sleep(0.01, result="ok"), timeout=0.5)
    print("短调用结果:", result)
    assert result == "ok"
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
