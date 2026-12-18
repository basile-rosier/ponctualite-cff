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
    A[data.sbb.ch<br/>actual data, previous day only] -->|GitHub Actions, daily| B[data/raw/<br/>one Parquet per day]
    R[data.sbb.ch<br/>DiDok stop reference] -->|on demand| S[data/reference/<br/>stops.parquet]
    B --> C[dbt + DuckDB<br/>staging → intermediate → marts]
    S --> C
    C -->|export| M[data/marts/<br/>Parquet]
    M --> D[Streamlit]
```

| Step | Tool | Where |
| --- | --- | --- |
| Collection | Python, DuckDB | `ingest/fetch_day.py`, `ingest/fetch_stops.py`, `.github/workflows/collect.yml` |
| Transformation and tests | dbt, DuckDB | `transform/`, `scripts/export_marts.py` |
| Dashboard | Streamlit | `dashboard/app.py` |

## Models

![dbt lineage graph: two sources, two staging models, one intermediate model, two marts](docs/lineage.png)

- **Staging** renames and types the source columns, and fixes actual times
  recorded one day too early (see pitfalls below).
- **Intermediate** (`int_stop_delays`) drops pass-throughs, computes arrival
  and departure delays from measured times only, flags late arrivals
  (3 minutes or more, the SBB threshold) and adds the canton of each stop.
- **Marts** aggregate French-speaking Switzerland (VD, NE, GE, JU, FR, VS) by
  station (`mart_station_punctuality`) and by line (`mart_line_punctuality`).

26 dbt tests run on every build: keys, accepted values, the grain of each mart,
shares between 0 and 1, and no arrival more than 10 minutes early. Two of them
only warn: delays over 3 hours, which are rare but real (night trains), and the
contract with the source delay column, which should alert if SBB change how it
is computed without blocking the daily build. If a test fails, the raw day is
still saved but the marts are not refreshed, so the dashboard keeps the last
figures that passed every test.

## Data

- **Actual data:** [SBB actual data, previous day](https://data.sbb.ch/explore/dataset/ist-daten-sbb/)
  on data.sbb.ch, itself fed by [opentransportdata.swiss](https://opentransportdata.swiss).
  Source: SBB CFF FFS. Please credit the source when reusing the data.
- **Stop reference:** the official list of Swiss stops (DiDok service points)
  from data.sbb.ch, about 31,000 stops with their canton and municipality.
  The actual data only gives a stop number; this reference adds the canton.
- **Grain:** one row per train stop (or pass-through) per operating day,
  about 70,000 rows a day, SBB trains only.
- **History:** the API only exposes the previous day, which SBB publish around
  08:45 UTC. A workflow collects it three times a day (10:15, 12:40 and
  16:15 UTC): GitHub often starts scheduled runs late, so the later runs are
  safety nets and do nothing if the day is already saved. A day missed by all
  three runs is lost.
- **Checks at collection time:** expected columns present, exactly one
  operating day, at least 10,000 rows, and the row count matches what the API
  announces. Files are stored unchanged, only recompressed with zstd (about
  1.3 MB a day).

### Known pitfalls in the raw data

Each pitfall is handled in the models. Those that are data errors (wrong
dates, a changing source delay, unexpected statuses) are also caught by dbt
tests, so they cannot come back unnoticed.

- **Midnight date error:** some actual times are recorded one day too early.
  On 13 December 2026, a night IC2 through the Gotthard (Zug – Arth-Goldau –
  Bellinzona – Biasca) showed delays of about -24 hours. Staging shifts any
  actual time more than 12 hours before its scheduled time forward by one day.
- `an_versp_sek` (arrival delay in seconds) is "scheduled minus actual", the
  **opposite sign** of a delay. On measured arrivals it matches the recomputed
  delay exactly, sign aside (116,948 of 116,954 rows), but it keeps the
  midnight date error. It is not used: delays are recomputed from the
  timestamps instead.
- Actual times have a status: `REAL`, `PROGNOSE` (forecast), `UNBEKANNT`
  (unknown) or empty. Only `REAL` values measure punctuality.
- Cancelled stops (`faellt_aus_tf`) and pass-throughs (`durchfahrt_tf`) must
  be counted separately.
- **Trains without a line number** (EC, TER, RE…) repeat their category as
  line name, so one "line" mixes unrelated trains. They are excluded from the
  rankings.
- **Line names are not unique in Switzerland:** there is another S30 in Ticino
  (Bellinzona – Cadenazzo) and another S31 around Basel. The marts filter on
  the French-speaking cantons first, so they are not affected, but a national
  analysis by line name would mix three unrelated lines.
- **Stations abroad and small samples:** the data includes stations outside
  Switzerland, which have no canton, and stations with very few trains, where
  one late train means 100% late (Goppenstein). Rankings only keep stations and
  lines with at least 50 measured arrivals (`has_enough_data`).

## Run it locally

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; use source .venv/bin/activate elsewhere
pip install -r requirements.txt -r dashboard/requirements.txt

python ingest/fetch_day.py    # adds yesterday if it is not there yet
python ingest/fetch_stops.py  # refreshes the stop reference (rarely needed)

cd transform
dbt debug --profiles-dir .
dbt build --profiles-dir .
cd ..

python scripts/export_marts.py
streamlit run dashboard/app.py
```

## Questions

**Answered** (see [Findings](#findings)):

- Which lines and stations in French-speaking Switzerland run late most often?
- S-Bahn, regional or long-distance trains: which keep to the timetable?

**Next:**

- At which hours and on which days are trains late?
- What is the risk of missing a connection in Lausanne or Geneva?

## Licence

Code under the [MIT licence](LICENSE). The data belongs to SBB and is
republished here with attribution, under the terms of its source.
