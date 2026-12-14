"""用 asyncio.gather 并发扇出多个模拟 LLM 调用并汇总结果。"""
import asyncio
import time


async def mock_llm(prompt: str, delay: float = 0.05) -> dict:
    await asyncio.sleep(delay)
    return {"prompt": prompt, "answer": f"echo:{prompt}", "chars": len(prompt)}


async def main() -> None:
    prompts = [f"Q{i}" for i in range(5)]
    t0 = time.perf_counter()
    results = await asyncio.gather(*(mock_llm(p) for p in prompts))
    elapsed = time.perf_counter() - t0
    print("并发结果数:", len(results))
    for r in results:
        print(" ", r)
    print(f"耗时约 {elapsed:.3f}s（串行约 0.25s）")
    assert len(results) == 5
    assert elapsed < 0.2
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
