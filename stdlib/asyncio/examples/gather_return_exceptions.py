"""gather(return_exceptions=True)：一批工具调用中单个失败不拖垮整批。"""
import asyncio


async def tool(name: str) -> str:
    await asyncio.sleep(0.01)
    if name == "bad":
        raise ValueError("tool failed")
    return f"{name}:ok"


async def main() -> None:
    results = await asyncio.gather(
        tool("search"),
        tool("bad"),
        tool("calc"),
        return_exceptions=True,
    )
    print("原始结果:")
    for r in results:
        print(" ", type(r).__name__, r)
    oks = [r for r in results if not isinstance(r, BaseException)]
    errs = [r for r in results if isinstance(r, BaseException)]
    assert oks == ["search:ok", "calc:ok"]
    assert len(errs) == 1 and isinstance(errs[0], ValueError)
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
