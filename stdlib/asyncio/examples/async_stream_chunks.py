"""async for 消费模拟 LLM 流式 chunk，拼出完整回答。"""
import asyncio


async def stream_answer(prompt: str):
    for part in ["Hel", "lo", ", ", prompt, "!"]:
        await asyncio.sleep(0.01)
        yield part


async def main() -> None:
    chunks = []
    async for c in stream_answer("Agent"):
        chunks.append(c)
        print("chunk:", repr(c))
    text = "".join(chunks)
    print("全文:", text)
    assert text == "Hello, Agent!"
    print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
