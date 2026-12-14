"""summarize-fixed-bullets: 把短会议稿收成恰好 N 条中文要点（structured list）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _gallery_runtime import apply_ollama_env
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, field_validator

N_BULLETS = 3


class BulletSummary(BaseModel):
    bullets: list[str] = Field(description=f"恰好 {N_BULLETS} 条中文要点，不要编号")

    @field_validator("bullets")
    @classmethod
    def exactly_n(cls, value: list[str]) -> list[str]:
        if len(value) != N_BULLETS:
            raise ValueError(f"需要恰好 {N_BULLETS} 条，实际 {len(value)} 条")
        return value


def main() -> None:
    cfg = apply_ollama_env()
    model = ChatOpenAI(model=cfg["OPENAI_MODEL"], temperature=0, max_tokens=2048)
    notes = "讨论了发版窗口、回滚预案，以及值班表更新。"
    result = model.with_structured_output(BulletSummary, method="json_schema").invoke(
        [
            (
                "system",
                f"把内容总结为恰好 {N_BULLETS} 条中文要点，写入 bullets 数组；"
                "每条一句，不补充原文没有的信息。",
            ),
            ("human", notes),
        ]
    )
    for line in result.bullets:
        print(f"- {line}")


if __name__ == "__main__":
    main()
