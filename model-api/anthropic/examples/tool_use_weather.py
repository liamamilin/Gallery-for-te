#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model

def main():
    client, mode = make_client()
    tools = [{
        "name": "get_weather",
        "description": "查询城市天气",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    }]
    msg = client.messages.create(
        model=model(),
        max_tokens=128,
        tools=tools,
        messages=[{"role": "user", "content": "杭州天气怎么样？"}],
    )
    print("mode=", mode)
    print("stop_reason=", msg.stop_reason)
    blocks = [b for b in msg.content if getattr(b, "type", None) == "tool_use"]
    print("tool_blocks=", [(b.name, dict(b.input)) for b in blocks])
    assert blocks or mode == "external"  # 真实模型可能直接文本回答
    if blocks:
        assert blocks[0].name == "get_weather"
    print("OK: tool use")

if __name__ == "__main__":
    main()
