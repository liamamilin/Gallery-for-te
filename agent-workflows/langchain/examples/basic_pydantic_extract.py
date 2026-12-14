"""basic-pydantic-extract: 从短文本抽出联系人字段（Pydantic + structured output）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _gallery_runtime import apply_ollama_env
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class Contact(BaseModel):
    name: str | None = Field(description="原文中的姓名，缺失则为 null")
    email: str | None = Field(description="原文中的邮箱，缺失则为 null")
    phone: str | None = Field(description="原文中的电话，缺失则为 null")


def main() -> None:
    cfg = apply_ollama_env()
    # max_tokens: qwen3.5 thinking 会占 completion，过小会导致空 content / 卡住感
    model = ChatOpenAI(model=cfg["OPENAI_MODEL"], temperature=0, max_tokens=2048)
    text = "你好，我是林沫，邮箱 lin@example.com，电话未提供。"
    result = model.with_structured_output(Contact, method="json_schema").invoke(
        [
            ("system", "只提取原文明示的信息；缺失字段填写 null。"),
            ("human", text),
        ]
    )
    print(result.model_dump_json())


if __name__ == "__main__":
    main()
