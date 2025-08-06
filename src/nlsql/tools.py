# src/nlsql/tools.py
from pathlib import Path
import duckdb
import polars as pl

DB_PATH = Path("data/chinook.duckdb")


def run_sql(sql: str, limit: int = 100) -> pl.DataFrame:
    """
    Execute a SELECT query against DuckDB, enforce safety and a LIMIT.
    Returns a Polars DataFrame.
    """
    sql_clean = sql.strip().rstrip(";")
    low = sql_clean.lower()
    if not low.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    if "limit" not in low:
        sql_clean += f" LIMIT {limit}"

    con = duckdb.connect(str(DB_PATH))
    # fetch as Arrow table, convert to Polars
    # Is this necessary? Yes, because Polars doesn't support DuckDB directly
    arrow_tbl = con.execute(sql_clean).arrow()
    df = pl.from_arrow(arrow_tbl)
    con.close()
    return df
