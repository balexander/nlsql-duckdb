from pathlib import Path
import json
import duckdb

CACHE_PATH = Path(".cache/schema.json")
DB_PATH = Path("data/chinook.duckdb")


def inspect_schema(force_refresh: bool = False) -> dict:
    if CACHE_PATH.exists() and not force_refresh:
        return json.loads(CACHE_PATH.read_text())

    con = duckdb.connect(str(DB_PATH))
    meta: dict = {}

    tables = con.execute("SHOW TABLES").fetchall()
    for (tbl,) in tables:
        cols = con.execute(f"PRAGMA table_info('{tbl}')").fetchdf()
        sample = (
            con.execute(f"SELECT * FROM {tbl} LIMIT 3").fetchdf().to_dict("records")
        )

        meta[tbl] = {
            "columns": cols["name"].tolist(),
            "types": dict(zip(cols["name"], cols["type"])),
            "sample": sample,
        }

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    # <-- updated here:
    CACHE_PATH.write_text(json.dumps(meta, indent=2, default=str))
    con.close()
    return meta
