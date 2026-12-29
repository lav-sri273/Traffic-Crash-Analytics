import os
import sqlite3
import pandas as pd
import streamlit as st
from src.queries import ADVANCED_QUERIES, EXPLORATION_QUERIES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "traffic_crashes.db")

st.set_page_config(
    page_title="Traffic Crash Analytics & Safety Intelligence",
    layout="wide",
)


@st.cache_data(ttl=600)
def run_query(sql: str, params: tuple = ()) -> pd.DataFrame:
    """Execute a SQL query against SQLite and return a DataFrame."""
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def get_filter_options() -> tuple[list[str], list[str], list[str]]:
    years_df = run_query(
        "SELECT DISTINCT year FROM CrashTable WHERE year IS NOT NULL AND year <> 'None' ORDER BY year;"
    )
    weather_df = run_query(
        "SELECT DISTINCT WEATHER_CONDITION FROM CrashTable WHERE WEATHER_CONDITION IS NOT NULL ORDER BY WEATHER_CONDITION;"
    )
    streets_df = run_query(
        """
        SELECT STREET_NAME
        FROM CrashTable
        WHERE STREET_NAME IS NOT NULL
        GROUP BY STREET_NAME
        ORDER BY COUNT(CRASH_RECORD_ID) DESC
        LIMIT 100;
        """
    )
    return (
        ["All"] + years_df["year"].astype(str).tolist(),
        ["All"] + weather_df["WEATHER_CONDITION"].astype(str).tolist(),
        ["All"] + streets_df["STREET_NAME"].astype(str).tolist(),
    )


def main() -> None:
    st.title("Traffic Crash Analytics & Safety Intelligence Platform")
    st.caption(
        "SQL-powered analytics dashboard connected directly to the Chicago Traffic Crashes SQLite database."
    )

    if not os.path.exists(DB_PATH):
        st.error(
            f"Database file not found at `{DB_PATH}`. "
            "Run `python src/load_data.py` first to load your dataset."
        )
        st.stop()

    # Sidebar filters for dynamic exploration
    st.sidebar.header("Dynamic Exploration Filters")
    years, weathers, streets = get_filter_options()
    selected_year = st.sidebar.selectbox("Year", years)
    selected_weather = st.sidebar.selectbox("Weather Condition", weathers)
    selected_street = st.sidebar.selectbox("Street Name (Top 100)", streets)

    # Top KPI row
    kpi_df = run_query(EXPLORATION_QUERIES["overview_kpis"]["sql"])
    if not kpi_df.empty:
        row = kpi_df.iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Crashes", f"{int(row['total_crashes']):,}")
        c2.metric("Total Injuries", f"{int(row['total_injuries']):,}")
        c3.metric("Total Fatalities", f"{int(row['total_fatalities']):,}")
        c4.metric("Unique Streets", f"{int(row['unique_streets']):,}")

    st.divider()

    # Dynamic filtered summary table
    st.subheader("Filtered Crash Breakdown (Dynamic SQL)")
    clauses = ["1=1"]
    params = []
    if selected_year != "All":
        clauses.append("year = ?")
        params.append(selected_year)
    if selected_weather != "All":
        clauses.append("WEATHER_CONDITION = ?")
        params.append(selected_weather)
    if selected_street != "All":
        clauses.append("STREET_NAME = ?")
        params.append(selected_street)

    where_sql = " AND ".join(clauses)
    dynamic_sql = f"""
        SELECT
            FIRST_CRASH_TYPE,
            COUNT(CRASH_RECORD_ID) AS total_crashes,
            SUM(CASE WHEN COALESCE(INJURIES_TOTAL, 0) > 0 THEN 1 ELSE 0 END) AS injury_crashes,
            ROUND(SUM(COALESCE(INJURIES_TOTAL, 0)), 0) AS total_injuries
        FROM CrashTable
        WHERE {where_sql}
          AND FIRST_CRASH_TYPE IS NOT NULL
        GROUP BY FIRST_CRASH_TYPE
        ORDER BY total_crashes DESC
        LIMIT 15;
    """
    filtered_df = run_query(dynamic_sql, tuple(params))
    st.dataframe(filtered_df, use_container_width=True)
    st.info(
        f"Showing crash types for Year={selected_year}, "
        f"Weather={selected_weather}, Street={selected_street}."
    )

    st.divider()

    # All 15 mandatory SQL query outputs
    st.header("Core SQL Analytics (15 Queries)")
    for item in ADVANCED_QUERIES:
        st.subheader(item["title"])
        try:
            df = run_query(item["sql"])
            st.dataframe(df, use_container_width=True)
            st.caption(f"**Business Insight:** {item['insight']}")
        except Exception as exc:
            st.warning(
                f"Could not execute `{item['id']}`: {exc}. "
                "Verify column names in your dataset match the query."
            )


if __name__ == "__main__":
    main()
