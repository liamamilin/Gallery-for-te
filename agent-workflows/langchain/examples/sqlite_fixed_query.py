"""查出 SQLite 中待发货订单并打印结果（无 LLM）。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

FIXTURE_SQL = Path(__file__).resolve().parents[1] / "fixtures" / "sqlite-fixed-query" / "seed.sql"


def main() -> None:
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(FIXTURE_SQL.read_text(encoding="utf-8"))
        rows = conn.execute(
            "SELECT id FROM orders WHERE status = ? ORDER BY id LIMIT 10",
            ("pending",),
        ).fetchall()
        print(rows)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
