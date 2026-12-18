# Ponctualité CFF

**[Live dashboard →](https://cff-ponctualite.streamlit.app/)**

How punctual are Swiss trains, really? This project turns raw SBB (CFF) actual
departure and arrival times into clean, tested tables and a dashboard, with a
focus on French-speaking Switzerland.

It is an **analytics engineering** project: the interesting part is not the
chart, it is making messy operational data trustworthy.

> Status: data collected daily since 13 December 2026. Models and dashboard
> are live. Findings are **provisional** until more days are collected.

## Findings

- **The S30/S31 regional lines are among the least punctual in French-speaking
  Switzerland:** 14.6% and 14.5% of their arrivals are 3 minutes late or more,
  against about 9% for InterRegio, InterCity and RegioExpress trains. These two
  lines serve Lausanne – Palézieux – Romont – Fribourg and the Broye towards
  Payerne and Yverdon; the least punctual stations with enough data (Bossière,
  Vauderens, Cugy FR, Moreillon, Corcelles-Sud) are all on them.
- **Their bigger problem is cancellations:** about 5.4% of their stops were
  cancelled, against 1.0–2.9% for RegioExpress, InterRegio and InterCity
  trains (the closest single line is IC1, at 4.8%). A cancelled train never
  counts as late, so the punctuality rate alone understates how unreliable
  these lines are.

Based on 4 days of data (13 to 16 December 2026); to be confirmed as more days
are collected.

## Pipeline

```mermaid
flowchart LR
    A[data.sbb.ch<br/>previous day only] -->|GitHub Actions, daily| B[data/raw/<br/>one Parquet per day]
    B --> C[dbt + DuckDB<br/>staging → intermediate → marts]
    C --> D[Dashboard]
```

| Step | Tool | Where |
| --- | --- | --- |
| Collection | Python, DuckDB | `ingest/fetch_day.py`, `.github/workflows/collect.yml` |
| Transformation and tests | dbt, DuckDB | `transform/` |
| Dashboard | to come | |

## Data

- **Source:** [SBB actual data, previous day](https://data.sbb.ch/explore/dataset/ist-daten-sbb/)
  on data.sbb.ch, itself fed by [opentransportdata.swiss](https://opentransportdata.swiss).
  Source: SBB CFF FFS. Please credit the source when reusing the data.
- **Grain:** one row per train stop (or pass-through) per operating day,
  about 70,000 rows a day, SBB trains only.
- **History:** the API only exposes the previous day. A workflow collects it
  every day at 10:15 UTC, with a second run at 16:15 UTC as a safety net.
  A day missed by both runs is lost.
- **Checks at collection time:** expected columns present, exactly one
  operating day, at least 10,000 rows, and the row count matches what the API
  announces. Files are stored unchanged, only recompressed with zstd (about
  1.3 MB a day).

### Known pitfalls in the raw data

Found on the first days; each one becomes a dbt test.

- `an_versp_sek` (arrival delay in seconds) is "scheduled minus actual", the
  **opposite sign** of a delay. On measured arrivals it matches the recomputed
  delay exactly, sign aside (116,948 of 116,954 rows), but it keeps the
  midnight date error (about -24 h on a night train). It is not used: delays
  are recomputed from the timestamps instead.
- Actual times have a status: `REAL`, `PROGNOSE` (forecast), `UNBEKANNT`
  (unknown) or empty. Only `REAL` values measure punctuality.
- Cancelled stops (`faellt_aus_tf`) and pass-throughs (`durchfahrt_tf`) must
  be counted separately.

## Run it locally

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; use source .venv/bin/activate elsewhere
pip install -r requirements.txt

python ingest/fetch_day.py    # adds yesterday if it is not there yet

cd transform
dbt debug --profiles-dir .
dbt build --profiles-dir .
```

## Questions the dashboard will answer

- Which lines and stations in French-speaking Switzerland run late most often?
- At which hours and on which days?
- S-Bahn, regional or long-distance trains: which keep to the timetable?
- What is the risk of missing a connection in Lausanne or Geneva?

## Licence

Code under the [MIT licence](LICENSE). The data belongs to SBB and is
republished here with attribution, under the terms of its source.
