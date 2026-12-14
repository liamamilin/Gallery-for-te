"""生成 JSON Schema：给 LLM 工具调用、OpenAPI 或前端表单复用模型定义。"""

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SearchParams(BaseModel):
    """搜索工具参数"""

    model_config = ConfigDict(
        title="SearchParams",
        json_schema_extra={"examples": [{"query": "pydantic", "limit": 5}]},
    )

    query: str = Field(min_length=1, description="搜索关键词")
    limit: int = Field(default=10, ge=1, le=50, description="返回条数")
    sort: Literal["relevance", "date"] = "relevance"


def main() -> None:
    schema = SearchParams.model_json_schema()
    print(json.dumps(schema, ensure_ascii=False, indent=2))

    # 约束都被写进了 schema
    props = schema["properties"]
    assert props["limit"]["minimum"] == 1 and props["limit"]["maximum"] == 50
    assert schema["required"] == ["query"]
    assert props["sort"]["enum"] == ["relevance", "date"]
    print("\n-> schema 断言通过：required / minimum / maximum / enum 均存在")


if __name__ == "__main__":
    main()
