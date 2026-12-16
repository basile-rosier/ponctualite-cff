"""Export every dbt mart (tables named mart_*) to data/marts/<name>.parquet.

The dashboard reads these files, so it never needs dbt or the DuckDB database.
Run it after `dbt build`, from the repository root:

    python scripts/export_marts.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATABASE = ROOT / "transform" / "cff.duckdb"
OUT_DIR = ROOT / "data" / "marts"


def main() -> int:
    if not DATABASE.exists():
        print(f"{DATABASE} not found: run dbt build first.", file=sys.stderr)
        return 1

    con = duckdb.connect(str(DATABASE), read_only=True)
    marts = [
        row[0]
        for row in con.sql(
            "select table_name from information_schema.tables "
            "where table_schema = 'main' and table_type = 'BASE TABLE' "
            "and table_name like 'mart\\_%' escape '\\' order by table_name"
        ).fetchall()
    ]
    if not marts:
        print("No mart_* table found in the database.", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for mart in marts:
        out_file = OUT_DIR / f"{mart}.parquet"
        con.sql(
            f"copy (select * from main.{mart} order by all) "
            f"to '{out_file.as_posix()}' (format parquet, compression zstd)"
        )
        rows = con.sql(f"select count(*) from main.{mart}").fetchall()[0][0]
        print(f"{mart}: {rows} rows -> {out_file.relative_to(ROOT)}")

    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
