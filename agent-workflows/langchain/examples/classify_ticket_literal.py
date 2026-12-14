"""classify-ticket-literal: 用 Literal 封闭标签对客服工单分类。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _gallery_runtime import apply_ollama_env
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class Ticket(BaseModel):
    label: Literal["billing", "shipping", "product", "other"] = Field(
        description="工单类别，必须是四个固定值之一"
    )
    reason: str = Field(description="一句话说明分类依据")


def main() -> None:
    cfg = apply_ollama_env()
    model = ChatOpenAI(model=cfg["OPENAI_MODEL"], temperature=0, max_tokens=2048)
    text = "我的包裹丢了，运单号 SF123。"
    ticket = model.with_structured_output(Ticket, method="json_schema").invoke(
        [
            ("system", "把客服工单分到 billing/shipping/product/other 之一，并给出简短 reason。"),
            ("human", text),
        ]
    )
    print(ticket.model_dump_json())


if __name__ == "__main__":
    main()
