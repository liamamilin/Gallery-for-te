"""用 @tool 装饰器定义业务工具，再交给 CodeAgent 调用。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent, tool

from _gallery_runtime import make_openai_model


@tool
def sku_lookup(sku: str) -> str:
    """按 SKU 查询本地商品目录，返回价格与库存。

    Args:
        sku: 商品 SKU，例如 SKU-1001。
    """
    catalog = {
        "SKU-1001": {"name": "无线鼠标", "price_cny": 89, "stock": 42},
        "SKU-2002": {"name": "机械键盘", "price_cny": 399, "stock": 12},
        "SKU-3003": {"name": "显示器支架", "price_cny": 159, "stock": 0},
    }
    item = catalog.get(sku.strip().upper())
    if not item:
        return f"未找到 SKU={sku}"
    return (
        f"{item['name']} | 价格={item['price_cny']} 元 | 库存={item['stock']}"
    )


def main() -> None:
    model = make_openai_model()
    agent = CodeAgent(
        tools=[sku_lookup],
        model=model,
        max_steps=6,
        verbosity_level=1,
    )
    task = (
        "调用 sku_lookup 查询 SKU-2002，用中文回答商品名、价格和库存，"
        "并判断是否可下单（库存>0）。"
    )
    result = agent.run(task)
    print("=== RESULT ===")
    print(result)


if __name__ == "__main__":
    main()
