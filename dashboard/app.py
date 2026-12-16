"""Punctuality dashboard for French-speaking Switzerland, read from the dbt marts."""

from pathlib import Path

import pandas as pd
import streamlit as st

# Build the path from this file, so the app works wherever it is launched from.
MARTS_DIR = Path(__file__).resolve().parent.parent / "data" / "marts"
# French-speaking Switzerland, bilingual FR and VS included (same as the marts).
CANTONS = ["VD", "NE", "GE", "JU", "FR", "VS"]

STATIONS_FILE = MARTS_DIR / "mart_station_punctuality.parquet"
LINES_FILE = MARTS_DIR / "mart_line_punctuality.parquet"


# Cached: Streamlit reruns the whole script on every click, the files are read once.
# The files' modification times are part of the cache key, so a new export of the
# marts is picked up automatically instead of serving stale data. The arguments are
# unused in the body on purpose, and must not start with "_": Streamlit leaves
# such arguments out of the cache key.
@st.cache_data
def load_marts(stations_mtime: float, lines_mtime: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    stations = pd.read_parquet(STATIONS_FILE)
    lines = pd.read_parquet(LINES_FILE)
    return stations, lines


st.title("Ponctualité des trains en Suisse romande")

all_stations, lines = load_marts(STATIONS_FILE.stat().st_mtime, LINES_FILE.stat().st_mtime)

selected_cantons = st.sidebar.multiselect("Cantons", CANTONS, default=CANTONS)
stations = all_stations[all_stations["canton_code"].isin(selected_cantons)]

# Key figures recomputed from the sums, not averaged over stations:
# a station with one train must not weigh as much as Lausanne.
measured = stations["measured_arrivals"].sum()
all_stops = stations["all_stops"].sum()

col_late, col_delay, col_cancelled = st.columns(3)
if measured > 0:
    late_share = stations["late_arrivals"].sum() / measured
    # Weighted average: each station's mean delay counts once per measured arrival.
    avg_delay = (stations["avg_delay_seconds"] * stations["measured_arrivals"]).sum() / measured
    col_late.metric("Trains en retard (3 min ou plus)", f"{late_share:.1%}")
    col_delay.metric("Retard moyen", f"{avg_delay:.0f} s")
else:
    col_late.metric("Trains en retard (3 min ou plus)", "–")
    col_delay.metric("Retard moyen", "–")
if all_stops > 0:
    cancelled_share = stations["cancelled_stops"].sum() / all_stops
    col_cancelled.metric("Arrêts supprimés", f"{cancelled_share:.1%}")
else:
    col_cancelled.metric("Arrêts supprimés", "–")

st.subheader("Les 10 gares les moins ponctuelles")
# Only stations with enough measured arrivals: one late train must not top the ranking.
least_punctual = (
    stations[stations["has_enough_data"]]
    .nlargest(10, "late_share")
    .assign(late_pct=lambda df: df["late_share"] * 100)
)
st.bar_chart(
    least_punctual,
    x="stop_name",
    y="late_pct",
    x_label="Gare",
    y_label="Trains en retard (%)",
    horizontal=True,
    sort="-late_pct",  # least punctual station on top
)

with st.expander("Toutes les gares"):
    st.dataframe(
        stations.sort_values("late_share", ascending=False).assign(
            late_pct=lambda df: df["late_share"] * 100,
            cancelled_pct=lambda df: df["cancelled_share"] * 100,
            avg_delay_min=lambda df: df["avg_delay_seconds"] / 60,
        ),
        hide_index=True,
        column_order=[
            "stop_name",
            "canton_code",
            "late_pct",
            "avg_delay_min",
            "cancelled_pct",
            "measured_arrivals",
            "has_enough_data",
        ],
        column_config={
            "stop_name": "Gare",
            "canton_code": "Canton",
            "late_pct": st.column_config.NumberColumn("En retard", format="%.1f %%"),
            "avg_delay_min": st.column_config.NumberColumn("Retard moyen", format="%.1f min"),
            "cancelled_pct": st.column_config.NumberColumn("Arrêts supprimés", format="%.1f %%"),
            "measured_arrivals": "Arrivées mesurées",
            "has_enough_data": "Assez de données",
        },
    )

st.subheader("Classement des lignes")
# Only numbered lines (not e.g. "EC / EC", which mixes unrelated trains)
# with enough measured arrivals. Lines are not filtered by canton: they cross several.
ranked_lines = (
    lines[lines["has_enough_data"] & lines["has_line_number"]]
    .sort_values("late_share", ascending=False)
    .assign(
        late_pct=lambda df: df["late_share"] * 100,
        cancelled_pct=lambda df: df["cancelled_share"] * 100,
        avg_delay_min=lambda df: df["avg_delay_seconds"] / 60,
        p90_delay_min=lambda df: df["p90_delay_seconds"] / 60,
    )
)
st.dataframe(
    ranked_lines,
    hide_index=True,
    column_order=[
        "line_name",
        "train_category",
        "late_pct",
        "avg_delay_min",
        "p90_delay_min",
        "cancelled_pct",
        "served_stations",
        "measured_arrivals",
    ],
    column_config={
        "line_name": "Ligne",
        "train_category": "Catégorie",
        "late_pct": st.column_config.NumberColumn("En retard", format="%.1f %%"),
        "avg_delay_min": st.column_config.NumberColumn("Retard moyen", format="%.1f min"),
        "p90_delay_min": st.column_config.NumberColumn("Retard p90", format="%.1f min"),
        "cancelled_pct": st.column_config.NumberColumn("Arrêts supprimés", format="%.1f %%"),
        "served_stations": "Gares desservies",
        "measured_arrivals": "Arrivées mesurées",
    },
)

# Period read from the mart itself, not from the raw files: if a dbt test fails,
# the workflow pushes the raw day but not the marts, and the caption must not
# announce a day the figures do not contain. Taken before the canton filter.
first_day = all_stations["first_operating_date"].min()
last_day = all_stations["last_operating_date"].max()
period = f"du {first_day:%d.%m.%Y} au {last_day:%d.%m.%Y}"
st.caption(
    "Source : CFF / opentransportdata.swiss, données réelles (Ist-Daten) "
    f"et référentiel des arrêts (DiDok). Période couverte : {period}. "
    "Un train est en retard à partir de 3 minutes, comme dans la mesure officielle des CFF."
)
