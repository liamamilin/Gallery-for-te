#!/usr/bin/env python3
"""最小 instructor 案例：从一句中文自我介绍里抽取 UserInfo。

运行：python examples/extract_basic_user_info.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os
from typing import Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []  # Mock 模式下记录 instructor 实际发出的请求体

TEXT = "我叫李雷，今年 28 岁，目前住在杭州。"
MOCK_REPLIES = [{"name": "李雷", "age": 28, "city": "杭州"}]


class UserInfo(BaseModel):
    """从文本中抽取的用户信息。"""

    name: str = Field(description="姓名")
    age: int = Field(description="年龄，整数")
    city: Optional[str] = Field(default=None, description="所在城市；文本没提到就返回 null")


def make_client() -> instructor.Instructor:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")
        raw = OpenAI(api_key="mock", base_url="http://mock.local/v1",
                     http_client=_mock_http_client(MOCK_REPLIES, CALLS))
    else:
        raw = OpenAI(api_key=os.environ["OPENAI_API_KEY"],
                     base_url=os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None)
    # from_openai 给 OpenAI 客户端包一层：create(...) 多出 response_model / max_retries 等参数
    return instructor.from_openai(raw)


def main() -> None:
    client = make_client()
    user = client.chat.completions.create(
        model=MODEL,
        response_model=UserInfo,  # 返回值直接是 UserInfo 实例，不是 JSON 字符串
        messages=[{"role": "user", "content": f"请抽取用户信息：{TEXT}"}],
    )
    print("类型:", type(user).__name__)
    print(user.model_dump_json(indent=2))

    if USE_MOCK:  # 仅 Mock 下做确定性断言
        tool = CALLS[0]["tools"][0]["function"]
        print("发给模型的 tool 名:", tool["name"], "| 必填字段:", sorted(tool["parameters"]["required"]))
        assert user.model_dump() == {"name": "李雷", "age": 28, "city": "杭州"}
        assert tool["name"] == "UserInfo" and CALLS[0]["tool_choice"]["function"]["name"] == "UserInfo"
        print("OK: instructor 把 UserInfo 的 JSON Schema 注入为 tool，并把返回解析成 Pydantic 对象")


# @@MOCK@@

if __name__ == "__main__":
    main()
