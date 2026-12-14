#!/usr/bin/env python3
"""Tool / Function Calling：模型选择 get_weather(city)，本地执行后再二次补全。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model, message_text

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询城市当前天气",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "城市名"}},
                "required": ["city"],
            },
        },
    }
]

def get_weather(city: str) -> dict:
    return {"city": city, "temp_c": 26, "cond": "晴"}

def main() -> None:
    client, mode = make_client()
    model = chat_model()
    print(f"[mode={mode}] model={model}")
    messages = [{"role": "user", "content": "杭州现在天气怎么样？请调用工具查询。"}]
    first = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_tokens=256,
        temperature=0,
    )
    msg = first.choices[0].message
    tool_calls = msg.tool_calls or []
    print("tool_calls:", tool_calls)
    if not tool_calls:
        # 部分本地模型不返回 tool_calls：仍断言 SDK 调用成功，记为可观察失败点
        text = message_text(msg)
        print("no tool_calls; assistant text:", text[:300])
        print("PARTIAL: 网关未返回 tool_calls（常见于部分本地模型）")
        return

    messages.append(msg.model_dump(exclude_none=True))
    for call in tool_calls:
        args = json.loads(call.function.arguments or "{}")
        result = get_weather(**args)
        print("tool result:", result)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, ensure_ascii=False),
            }
        )
    second = client.chat.completions.create(model=model, messages=messages, max_tokens=256, temperature=0)
    final = message_text(second.choices[0].message)
    print("final:", final[:500])
    assert "杭州" in final or "26" in final or mode == "mock"
    print("OK: function calling 两轮补全完成")

if __name__ == "__main__":
    main()
