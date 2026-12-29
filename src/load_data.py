import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "Traffic_Crashes.csv")
DB_PATH = os.path.join(BASE_DIR, "database", "traffic_crashes.db")
TABLE_NAME = "CrashTable"


def load_csv_to_sqlite(csv_path: str = CSV_PATH, db_path: str = DB_PATH) -> None:
    """Load cleaned Chicago Traffic Crashes CSV into SQLite and verify schema."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"Dataset not found at '{csv_path}'. "
            "Place your CSV file in the 'data/' directory and retry."
        )

    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    print(f"Reading CSV from: {csv_path}")

    # Load in chunks to handle 600,000+ rows cleanly without excessive RAM usage
    chunk_size = 50_000
    total_rows = 0

    with sqlite3.connect(db_path) as conn:
        for i, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunk_size, low_memory=False)):
            # Standardize column names by stripping accidental whitespace
            chunk.columns = [col.strip() for col in chunk.columns]

            # Ensure derived 'year' column exists if not already present
            if "year" not in chunk.columns and "CRASH_DATE" in chunk.columns:
                parsed_dates = pd.to_datetime(chunk["CRASH_DATE"], errors="coerce")
                chunk["year"] = parsed_dates.dt.year.astype("Int64").astype(str)

            if_exists_mode = "replace" if i == 0 else "append"
            chunk.to_sql(TABLE_NAME, conn, if_exists=if_exists_mode, index=False)
            total_rows += len(chunk)
            print(f"  Loaded {total_rows:,} rows...")

        create_indexes(conn)
        verify_database(conn)


def create_indexes(conn: sqlite3.Connection) -> None:
    """Add indexes on commonly queried columns to speed up analytics."""
    cursor = conn.cursor()
    index_statements = [
        f"CREATE INDEX IF NOT EXISTS idx_year ON {TABLE_NAME} (year)",
        f"CREATE INDEX IF NOT EXISTS idx_street ON {TABLE_NAME} (STREET_NAME)",
        f"CREATE INDEX IF NOT EXISTS idx_weather ON {TABLE_NAME} (WEATHER_CONDITION)",
        f"CREATE INDEX IF NOT EXISTS idx_crash_type ON {TABLE_NAME} (FIRST_CRASH_TYPE)",
        f"CREATE INDEX IF NOT EXISTS idx_crash_hour ON {TABLE_NAME} (CRASH_HOUR)",
    ]
    for stmt in index_statements:
        cursor.execute(stmt)
    conn.commit()
    print("Indexes created successfully.")


def verify_database(conn: sqlite3.Connection) -> None:
    """Verify row count, schema, and column data types in SQLite."""
    cursor = conn.cursor()

    cursor.execute(f"SELECT COUNT(CRASH_RECORD_ID) FROM {TABLE_NAME}")
    row_count = cursor.fetchone()[0]
    print(f"\n--- Verification Summary ---")
    print(f"Table Name : {TABLE_NAME}")
    print(f"Total Rows : {row_count:,}")

    cursor.execute(f"PRAGMA table_info({TABLE_NAME})")
    columns = cursor.fetchall()
    print("\nSchema (cid | name | type | notnull | default | pk):")
    for col in columns:
        print(f"  {col}")


if __name__ == "__main__":
    load_csv_to_sqlite()
