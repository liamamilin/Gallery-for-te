"""sql-agent-chinook: create_agent + list/schema/query tools over a mini Chinook SQLite."""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import AIMessage, ToolMessage

from _gallery_runtime import apply_ollama_env, chat_model_string

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "fixtures" / "sql-agent-chinook" / "seed.sql"
DB_PATH = ROOT / "fixtures" / "sql-agent-chinook" / "mini_chinook.db"
QUESTION = "How many albums does AC/DC have?"
FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH)\b",
    re.IGNORECASE,
)


def prepare_db() -> Path:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    try:
        con.executescript(SEED.read_text(encoding="utf-8"))
        con.commit()
    finally:
        con.close()
    return DB_PATH


def _connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


@tool
def sql_db_list_tables() -> str:
    """List user tables in the SQLite database (comma-separated)."""
    con = _connect()
    try:
        rows = con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
        tables = [r[0] for r in rows if not r[0].startswith("sqlite_")]
        return ", ".join(tables)
    finally:
        con.close()


@tool
def sql_db_schema(table_names: str) -> str:
    """Return CREATE SQL and 3 sample rows for comma-separated table names.
    Call sql_db_list_tables first. Example: Artist, Album"""
    con = _connect()
    try:
        valid = {
            r[0]
            for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            if not r[0].startswith("sqlite_")
        }
        parts: list[str] = []
        for raw in table_names.split(","):
            table = raw.strip()
            if not table:
                continue
            if table not in valid:
                parts.append(f"Error: table {table!r} not found")
                continue
            schema = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                (table,),
            ).fetchone()
            if schema and schema[0]:
                parts.append(schema[0])
            quoted = '"' + table.replace('"', '""') + '"'
            try:
                cur = con.execute(f"SELECT * FROM {quoted} LIMIT 3")
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description]
                sample = "\t".join(cols) + "\n" + "\n".join(
                    "\t".join(str(x) for x in row) for row in rows
                )
                parts.append(f"/*\n3 rows from {table}:\n{sample}\n*/")
            except Exception as exc:  # noqa: BLE001 — surface to agent
                parts.append(f"Error fetching sample rows: {exc}")
        return "\n\n".join(parts) if parts else "No tables requested."
    finally:
        con.close()


@tool
def sql_db_query(query: str) -> str:
    """Execute a read-only SQLite SELECT and return rows as a string.
    On error, fix the SQL and retry. Never run DML/DDL."""
    stripped = query.strip().rstrip(";")
    if FORBIDDEN.search(stripped):
        return "Error: only read-only SELECT queries are allowed."
    if not stripped.lower().startswith("select"):
        return "Error: query must start with SELECT."
    con = _connect()
    try:
        cur = con.execute(stripped)
        rows = cur.fetchall()
        return str(rows)
    except Exception as exc:  # noqa: BLE001 — agent retries on error text
        return f"Error: {exc}"
    finally:
        con.close()


def tool_names_used(messages: list) -> list[str]:
    names: list[str] = []
    for msg in messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                if name:
                    names.append(str(name))
        elif isinstance(msg, ToolMessage) and msg.name:
            names.append(msg.name)
    # preserve order, unique
    seen: set[str] = set()
    ordered: list[str] = []
    for n in names:
        if n not in seen:
            seen.add(n)
            ordered.append(n)
    return ordered


def main() -> None:
    apply_ollama_env()
    prepare_db()

    system_prompt = """
You are an agent designed to interact with a SQLite music-store database.
Given a question, create a correct SQLite SELECT, inspect the result, and answer.
Always LIMIT results to at most 5 rows unless the user asks otherwise.
Never run DML/DDL (INSERT/UPDATE/DELETE/DROP/…).

Workflow (do not skip):
1) Call sql_db_list_tables
2) Call sql_db_schema on the relevant tables
3) Call sql_db_query with a SELECT
If a query errors, rewrite and retry.

Answer briefly in English with the numeric fact when asked for a count.
""".strip()

    agent = create_agent(
        model=chat_model_string(),
        tools=[sql_db_list_tables, sql_db_schema, sql_db_query],
        system_prompt=system_prompt,
    )

    result = agent.invoke({"messages": [{"role": "user", "content": QUESTION}]})
    messages = result["messages"]
    used = tool_names_used(messages)
    final = messages[-1].content

    print("=== question ===")
    print(QUESTION)
    print("=== tools_used ===")
    print(", ".join(used) if used else "(none)")
    print("=== answer ===")
    print(final)


if __name__ == "__main__":
    main()
