import os
import sqlite3
import pandas as pd
from queries import ADVANCED_QUERIES

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "traffic_crashes.db")
RESULTS_DIR = os.path.join(BASE_DIR, "results")


def export_all_queries(db_path: str = DB_PATH, results_dir: str = RESULTS_DIR) -> None:
    """Run all 15 advanced SQL queries and export results as CSV files."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(
            f"Database not found at '{db_path}'. Run 'python src/load_data.py' first."
        )

    os.makedirs(results_dir, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        for item in ADVANCED_QUERIES:
            print(f"Running {item['title']}...")
            df = pd.read_sql_query(item["sql"], conn)
            out_path = os.path.join(results_dir, f"{item['id']}.csv")
            df.to_csv(out_path, index=False)
            print(f"  Saved {len(df):,} rows -> {out_path}")

    print("\nAll query results exported successfully.")


if __name__ == "__main__":
    export_all_queries()
