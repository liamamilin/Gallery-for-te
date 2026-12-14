#!/usr/bin/env python3
"""错误重试：模拟 429，按指数退避重试有限次后成功。"""
from __future__ import annotations

import time
from openai import OpenAI, RateLimitError, APIStatusError
import httpx


def main() -> None:
    attempts = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        if attempts["n"] < 3:
            return httpx.Response(
                429,
                json={"error": {"message": "Rate limit", "type": "rate_limit_error"}},
                headers={"retry-after": "0"},
            )
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-ok",
                "object": "chat.completion",
                "choices": [
                    {"index": 0, "message": {"role": "assistant", "content": "ok-after-retry"}, "finish_reason": "stop"}
                ],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            },
        )

    client = OpenAI(api_key="mock", base_url="http://mock.local/v1", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    max_retries = 4
    delay = 0.05
    last_err: Exception | None = None
    for i in range(max_retries):
        try:
            resp = client.chat.completions.create(
                model="mock",
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=16,
            )
            text = resp.choices[0].message.content
            print(f"attempt={i+1} http_calls={attempts['n']} reply={text}")
            assert text == "ok-after-retry"
            print("OK: 429 后退避重试成功")
            return
        except (RateLimitError, APIStatusError) as e:
            last_err = e
            print(f"attempt={i+1} got {type(e).__name__}, sleep {delay:.2f}s")
            time.sleep(delay)
            delay *= 2
    raise SystemExit(f"重试耗尽: {last_err}")

if __name__ == "__main__":
    main()
