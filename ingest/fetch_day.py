"""Download yesterday's SBB actual data (Ist-Daten) and store it as one Parquet file.

data.sbb.ch only exposes the previous operating day, so this script must run
every day: a missed day is lost. It is idempotent: if the file for that day
already exists, it does nothing.

Usage:
    python ingest/fetch_day.py            # save into data/raw/
    python ingest/fetch_day.py --force    # overwrite an existing day
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

import duckdb

DATASET = "ist-daten-sbb"
API = f"https://data.sbb.ch/api/explore/v2.1/catalog/datasets/{DATASET}"
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
USER_AGENT = "ponctualite-cff/1.0 (open data research project)"

# Columns the downstream models rely on. If SBB renames one, fail loudly.
REQUIRED_COLUMNS = {
    "betriebstag",
    "fahrt_bezeichner",
    "betreiber_abk",
    "linien_text",
    "verkehrsmittel_text",
    "faellt_aus_tf",
    "durchfahrt_tf",
    "bpuic",
    "haltestellen_name",
    "ankunftszeit",
    "an_prognose",
    "an_prognose_status",
    "abfahrtszeit",
    "ab_prognose",
    "ab_prognose_status",
}
MIN_ROWS = 10_000  # a normal day has about 70 000 rows


def http_get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def expected_row_count() -> int:
    payload = json.loads(http_get(f"{API}/records?limit=0"))
    return int(payload["total_count"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="overwrite an existing day")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    expected = expected_row_count()

    with tempfile.TemporaryDirectory() as tmp:
        download = Path(tmp) / "export.parquet"
        download.write_bytes(http_get(f"{API}/exports/parquet"))

        con = duckdb.connect()
        source = f"read_parquet('{download.as_posix()}')"
        columns = {row[0] for row in con.sql(f"describe select * from {source}").fetchall()}
        missing = REQUIRED_COLUMNS - columns
        if missing:
            print(f"ERROR: missing columns {sorted(missing)}", file=sys.stderr)
            return 1

        days, rows = con.sql(
            f"select list(distinct betriebstag order by betriebstag), count(*) from {source}"
        ).fetchall()[0]
        if len(days) != 1:
            print(f"ERROR: expected one operating day, got {days}", file=sys.stderr)
            return 1
        if rows < MIN_ROWS:
            print(f"ERROR: only {rows} rows, the export looks incomplete", file=sys.stderr)
            return 1
        if rows != expected:
            print(f"ERROR: export has {rows} rows, the API announces {expected}", file=sys.stderr)
            return 1

        day = days[0].isoformat()
        target = RAW_DIR / f"{day}.parquet"
        if target.exists() and not args.force:
            print(f"{day}: already saved, nothing to do")
            return 0

        # Store the raw rows unchanged, only recompressed (zstd) to keep the repo small.
        staged = Path(tmp) / "out.parquet"
        con.sql(
            f"copy (select * from {source}) to '{staged.as_posix()}' "
            "(format parquet, compression zstd)"
        )
        con.close()
        shutil.move(staged, target)

    size_kb = target.stat().st_size // 1024
    print(f"{day}: {rows} rows saved to {target.relative_to(RAW_DIR.parent.parent)} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
