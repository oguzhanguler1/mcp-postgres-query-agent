"""FastMCP server exposing read-only PostgreSQL discovery and query tools."""

from typing import Any

from fastmcp import FastMCP
from sqlalchemy import inspect, text

from hw_db import get_engine

mcp = FastMCP("PostgreSQL Query Tools")


def rows_to_markdown(rows: list[dict[str, Any]]) -> str:
    """Render SQLAlchemy mapping rows as a Markdown table."""
    if not rows:
        return "No rows returned."

    headers = list(rows[0].keys())
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    data_lines = [
        "| " + " | ".join(str(row[header]) for header in headers) + " |"
        for row in rows
    ]
    return "\n".join([header_line, separator_line, *data_lines])


@mcp.tool()
def list_tables() -> list[str]:
    """List tables available in the configured PostgreSQL database."""
    return inspect(get_engine()).get_table_names()


@mcp.tool()
def describe_table(table_name: str) -> dict[str, Any]:
    """Return column and foreign-key metadata for a table."""
    inspector = inspect(get_engine())
    available_tables = inspector.get_table_names()
    if table_name not in available_tables:
        raise ValueError(f"Unknown table: {table_name}")

    columns = [
        {
            "name": column["name"],
            "type": str(column["type"]),
            "nullable": column["nullable"],
        }
        for column in inspector.get_columns(table_name)
    ]
    return {
        "columns": columns,
        "foreign_keys": inspector.get_foreign_keys(table_name),
    }


@mcp.tool()
def run_select(sql: str, max_rows: int = 50) -> str:
    """Execute one read-only SELECT statement and return at most max_rows rows."""
    normalized = sql.strip().rstrip(";").strip()
    if not normalized.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    if ";" in normalized:
        raise ValueError("Only one SQL statement is allowed.")
    if not 1 <= max_rows <= 500:
        raise ValueError("max_rows must be between 1 and 500.")

    with get_engine().connect() as connection:
        result = connection.execute(text(normalized))
        rows = [dict(row) for row in result.mappings().fetchmany(max_rows)]

    return rows_to_markdown(rows)


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001,
        path="/mcp",
    )
