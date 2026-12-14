#!/usr/bin/env python3
"""列表提取：同一段文字里有多个人，用 List[Contact] 或「包装模型」一次抽全。

运行：python examples/extract_list_contacts.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os
from typing import List, Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = """会议纪要参会人：产品经理王芳（wangfang@example.com，电话 13800001111）；
后端工程师陈伟（chenwei@example.com）；设计师刘洋，联系方式暂缺。"""

_PEOPLE = [
    {"name": "王芳", "role": "产品经理", "email": "wangfang@example.com", "phone": "13800001111"},
    {"name": "陈伟", "role": "后端工程师", "email": "chenwei@example.com", "phone": None},
    {"name": "刘洋", "role": "设计师", "email": None, "phone": None},
]
# 注意：response_model=List[X] 时 instructor 内部会包成 {"tasks": [...]}，所以第 1、3 条 Mock 回复是这个形状
MOCK_REPLIES = [{"tasks": _PEOPLE}, {"contacts": _PEOPLE}, {"tasks": []}]


class Contact(BaseModel):
    name: str
    role: Optional[str] = Field(default=None, description="职位/角色")
    email: Optional[str] = None
    phone: Optional[str] = Field(default=None, description="手机号；文本没写就 null，不要编造")


class Directory(BaseModel):
    """写法二：自己定义包装模型，可以同时带上额外字段。"""

    contacts: List[Contact] = Field(description="文本中出现的全部联系人")


def make_client() -> instructor.Instructor:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")
        raw = OpenAI(api_key="mock", base_url="http://mock.local/v1",
                     http_client=_mock_http_client(MOCK_REPLIES, CALLS))
    else:
        raw = OpenAI(api_key=os.environ["OPENAI_API_KEY"],
                     base_url=os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None)
    return instructor.from_openai(raw)


def main() -> None:
    client = make_client()
    msgs = [{"role": "user", "content": f"抽取文中所有联系人：\n{TEXT}"}]

    # 写法一：直接 List[Contact]
    people = client.chat.completions.create(model=MODEL, response_model=List[Contact], messages=msgs)
    print(f"[List[Contact]] 共 {len(people)} 人:", [p.name for p in people])

    # 写法二：包装模型 Directory
    directory = client.chat.completions.create(model=MODEL, response_model=Directory, messages=msgs)
    print(f"[Directory]     共 {len(directory.contacts)} 人:", [c.name for c in directory.contacts])

    # 空列表是合法结果：文本里没人时不应报错
    nobody = client.chat.completions.create(
        model=MODEL, response_model=List[Contact],
        messages=[{"role": "user", "content": "抽取联系人：今天天气不错。"}],
    )
    print("[无联系人文本] 结果:", nobody)

    if USE_MOCK:
        assert [p.name for p in people] == ["王芳", "陈伟", "刘洋"]
        assert directory.contacts[2].phone is None and nobody == []
        names = [c["tools"][0]["function"]["name"] for c in CALLS]
        print("三次请求的 tool 名:", names)
        assert names == ["IterableContact", "Directory", "IterableContact"]
        print("OK: List[Contact] 与包装模型都能抽全；空列表不报错")


# @@MOCK@@

if __name__ == "__main__":
    main()
