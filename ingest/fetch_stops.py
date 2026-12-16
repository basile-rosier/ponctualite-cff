"""Download the Swiss stop reference (DiDok service points) with their canton.

The actual data only gives a stop number (bpuic) and a name. This reference adds
the canton, so the models can filter on a region such as French-speaking
Switzerland. Stops rarely change: run it again only when needed.

Usage:
    python ingest/fetch_stops.py
"""

from __future__ import annotations

import datetime as dt
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

import duckdb

DATASET = "dienststellen-gemass-opentransportdataswiss"
API = f"https://data.sbb.ch/api/explore/v2.1/catalog/datasets/{DATASET}"
OUT_FILE = Path(__file__).resolve().parent.parent / "data" / "reference" / "stops.parquet"
USER_AGENT = "ponctualite-cff/1.0 (open data research project)"
COLUMNS = [
    "number",
    "designationofficial",
    "cantonabbreviation",
    "cantonname",
    "municipalityname",
    "geopos",
]
MIN_ROWS = 10_000  # about 31 000 Swiss stops are valid at a given date


def main() -> int:
    today = dt.date.today().isoformat()
    params = {
        "select": ",".join(COLUMNS),
        # Only Swiss stops valid today: one row per stop number.
        "where": (
            'isocountrycode="CH"'
            f" and validfrom<=date'{today}' and validto>=date'{today}'"
        ),
    }
    url = f"{API}/exports/parquet?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    with tempfile.TemporaryDirectory() as tmp:
        tmp_file = Path(tmp) / "stops.parquet"
        with urllib.request.urlopen(request, timeout=300) as response, open(tmp_file, "wb") as f:
            shutil.copyfileobj(response, f)

        con = duckdb.connect()
        rows, distinct = con.sql(
            f"select count(*), count(distinct number) from read_parquet('{tmp_file.as_posix()}')"
        ).fetchall()[0]
        if rows < MIN_ROWS:
            print(f"Only {rows} stops downloaded, expected at least {MIN_ROWS}.", file=sys.stderr)
            return 1
        if rows != distinct:
            print(f"{rows} rows but {distinct} distinct stop numbers.", file=sys.stderr)
            return 1

        OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        con.sql(
            f"copy (select * from read_parquet('{tmp_file.as_posix()}') order by number) "
            f"to '{OUT_FILE.as_posix()}' (format parquet, compression zstd)"
        )
        con.close()

    print(f"Saved {rows} stops to {OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
