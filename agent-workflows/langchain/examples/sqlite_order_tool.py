"""用 @tool 参数化查询 SQLite 订单（无模型，可直接 invoke tool）。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from langchain.tools import tool

FIXTURE_SQL = Path(__file__).resolve().parents[1] / "fixtures" / "sqlite-order-tool" / "seed.sql"

conn = sqlite3.connect(":memory:")
conn.executescript(FIXTURE_SQL.read_text(encoding="utf-8"))
conn.commit()


@tool
def find_orders(sku: str) -> list[tuple]:
    """Find order rows by sku using a parameterized SELECT."""
    return list(
        conn.execute("SELECT id, sku, qty FROM orders WHERE sku = ?", (sku,))
    )


def main() -> None:
    print(find_orders.invoke({"sku": "coffee"}))


if __name__ == "__main__":
    main()
