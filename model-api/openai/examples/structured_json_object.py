#!/usr/bin/env python3
"""结构化 JSON：response_format=json_object，解析城市天气对象。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model, message_text

SCHEMA_HINT = (
    "只输出 JSON 对象，键为 city(string)、temp(number)、unit(string，固定为 C)。"
    "不要输出其它文字。"
)

def main() -> None:
    client, mode = make_client()
    model = chat_model()
    print(f"[mode={mode}] model={model}")
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SCHEMA_HINT},
            {"role": "user", "content": "杭州今天大约 26 摄氏度。"},
        ],
        response_format={"type": "json_object"},
        max_tokens=256,
        temperature=0,
    )
    raw = message_text(resp.choices[0].message).strip()
    # 思考模型可能夹杂非 JSON：截取首个 {...}
    if "{" in raw:
        raw = raw[raw.index("{") : raw.rindex("}") + 1]
    print("raw:", raw[:500])
    data = json.loads(raw)
    print("parsed:", data)
    assert "city" in data and "temp" in data
    print("OK: json_object 可被 json.loads 解析")

if __name__ == "__main__":
    main()
