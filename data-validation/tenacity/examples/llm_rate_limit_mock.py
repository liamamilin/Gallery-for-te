"""模拟 LLM API 抖动后成功：429 限流、超时、503 → 带 jitter 的指数退避 → 成功；400 参数错误不重试。

注意：这里的 FakeLLM 是本地模拟，不访问任何真实模型服务。重试逻辑本身是真实 tenacity。
"""

import random

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)


class RateLimitError(Exception):
    status_code = 429


class ServiceUnavailable(Exception):
    status_code = 503


class BadRequest(Exception):
    status_code = 400


class FakeLLM:
    def __init__(self, script: list):
        self.script = list(script)
        self.calls = 0

    def complete(self, prompt: str) -> str:
        self.calls += 1
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step


slept: list[float] = []
RETRYABLE = (RateLimitError, ServiceUnavailable, TimeoutError)


def make_caller(llm: FakeLLM):
    @retry(
        retry=retry_if_exception_type(RETRYABLE),
        wait=wait_random_exponential(multiplier=1, max=20),  # Full Jitter：[0, min(max, 2^n * multiplier)]
        stop=stop_after_attempt(6),
        sleep=slept.append,  # 不真睡
        reraise=True,
    )
    def ask(prompt: str) -> str:
        return llm.complete(prompt)

    return ask


def main() -> None:
    random.seed(42)  # 固定抖动，输出可复现

    print("== 429 -> 超时 -> 503 -> 成功 ==")
    llm = FakeLLM([RateLimitError("429"), TimeoutError("read timeout"), ServiceUnavailable("503"), "你好，这是模型回答。"])
    answer = make_caller(llm)("你好")
    print("回答:", answer, "| 调用次数:", llm.calls)
    print("退避秒数(含 jitter):", [round(s, 3) for s in slept])
    assert answer.startswith("你好") and llm.calls == 4 and len(slept) == 3
    # 每次等待不超过当次窗口上限 1, 2, 4
    assert slept[0] <= 1 and slept[1] <= 2 and slept[2] <= 4

    print("== 400 参数错误：不重试 ==")
    llm2 = FakeLLM([BadRequest("prompt too long"), "不会走到这里"])
    try:
        make_caller(llm2)("x")
    except BadRequest as exc:
        print("立即抛出:", exc, "| 调用次数:", llm2.calls)
        assert llm2.calls == 1

    print("== 一直限流：6 次后放弃，原样抛出 ==")
    llm3 = FakeLLM([RateLimitError("429")] * 10)
    try:
        make_caller(llm3)("x")
    except RateLimitError:
        print("放弃，调用次数:", llm3.calls)
        assert llm3.calls == 6
    print("PASS")


if __name__ == "__main__":
    main()
