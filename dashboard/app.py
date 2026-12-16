"""Punctuality dashboard for French-speaking Switzerland, read from the dbt marts."""

from pathlib import Path

import pandas as pd
import streamlit as st

# Build the path from this file, so the app works wherever it is launched from.
MARTS_DIR = Path(__file__).resolve().parent.parent / "data" / "marts"


# Cached: Streamlit reruns the whole script on every click, the files are read once.
@st.cache_data
def load_marts() -> tuple[pd.DataFrame, pd.DataFrame]:
    stations = pd.read_parquet(MARTS_DIR / "mart_station_punctuality.parquet")
    lines = pd.read_parquet(MARTS_DIR / "mart_line_punctuality.parquet")
    return stations, lines


st.title("Ponctualité des trains en Suisse romande")

stations, lines = load_marts()

st.dataframe(stations)
