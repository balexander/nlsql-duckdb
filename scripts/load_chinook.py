#!/usr/bin/env python
"""
Loads the Chinook SQLite DB into DuckDB (data/chinook.duckdb).

Run:  python scripts/load_chinook.py
"""

from pathlib import Path
import sqlite3
import duckdb

SRC = Path("data/chinook.db")
DST = Path("data/chinook.duckdb")

# 1) Read table list via sqlite3
src_conn = sqlite3.connect(str(SRC))
cursor = src_conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
src_conn.close()

# 2) Copy into DuckDB
con = duckdb.connect(str(DST))
con.execute("INSTALL sqlite; LOAD sqlite")
con.execute(f"ATTACH '{SRC}' AS src")

for tbl in tables:
    print(f"copying {tbl}")
    con.execute(f"CREATE OR REPLACE TABLE {tbl} AS SELECT * FROM src.{tbl}")

con.close()
print(f"✅  DuckDB ready at {DST}")
