# Traffic Crash Analytics & Safety Intelligence Platform

An end-to-end SQL, Python, and Streamlit analytics platform built on the **Chicago Traffic Crashes** dataset.

## Project Structure
- `src/load_data.py` — Loads the CSV into SQLite (`database/traffic_crashes.db`) as `CrashTable` and verifies schema/row count.
- `src/queries.py` — Exploration queries and all 15 advanced SQL queries (CTEs, window functions, aggregations).
- `src/run_analysis.py` — Executes all 15 queries and exports CSV results to `results/`.
- `app.py` — Interactive Streamlit dashboard displaying live SQL query outputs and business insights.

## Setup & Run Steps

1. **Install dependencies** (Python 3.9+):
   ```bash
   pip install -r requirements.txt
   ```

2. **Add the dataset**:
   Place the cleaned Chicago Traffic Crashes CSV file at:
   ```text
   data/Traffic_Crashes.csv
   ```

3. **Load data into SQLite & verify schema**:
   ```bash
   python src/load_data.py
   ```

4. **Export SQL query results to CSV**:
   ```bash
   python src/run_analysis.py
   ```

5. **Launch the Streamlit dashboard**:
   ```bash
   streamlit run app.py
   ```
