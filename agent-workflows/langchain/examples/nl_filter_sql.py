"""自然语言 → 受控筛选条件 → 参数化 SQL（本地 9B structured output）。"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Literal

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from _gallery_runtime import apply_ollama_env

FIXTURE_SQL = Path(__file__).resolve().parents[1] / "fixtures" / "nl-filter-sql" / "seed.sql"


class OrderFilter(BaseModel):
    """封闭枚举：只允许按发货状态筛选，禁止自由 SQL。"""

    status: Literal["pending", "sent", "unsupported"] = Field(
        description="pending=待发货, sent=已发货; 其他意图用 unsupported"
    )


def main() -> None:
    cfg = apply_ollama_env()
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(FIXTURE_SQL.read_text(encoding="utf-8"))
        model = ChatOpenAI(
            model=cfg["OPENAI_MODEL"],
            temperature=0,
            base_url=cfg["OPENAI_API_BASE"],
            api_key=cfg["OPENAI_API_KEY"],
        )
        parsed = model.with_structured_output(OrderFilter).invoke(
            [
                (
                    "system",
                    "将用户问题解析为订单发货状态筛选。"
                    "只允许 pending 或 sent；无法映射时用 unsupported。",
                ),
                ("human", "哪些订单已经发货？"),
            ]
        )
        if parsed.status == "unsupported":
            print("仅支持按发货状态查订单。")
            return
        rows = conn.execute(
            "SELECT id FROM orders WHERE status = ? ORDER BY id LIMIT 10",
            (parsed.status,),
        ).fetchall()
        print({"filter": parsed.model_dump(), "rows": rows})
    finally:
        conn.close()


if __name__ == "__main__":
    main()
