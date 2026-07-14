from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from src.extract import default_date_range, extract_all
from src.load import load_all
from src.transform import apply_analytics_views

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "weather_warehouse.db"
SQL_PATH = PROJECT_ROOT / "sql" / "analytics_views.sql"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the German weather data pipeline.")
    parser.add_argument("--start-date", help="Start date YYYY-MM-DD")
    parser.add_argument("--end-date", help="End date YYYY-MM-DD")
    parser.add_argument("--days-back", type=int, default=14, help="Historical days to fetch when dates are omitted")
    args = parser.parse_args()

    start_date, end_date = (args.start_date, args.end_date) if args.start_date and args.end_date else default_date_range(args.days_back)

    raw_files = extract_all(RAW_DIR, start_date, end_date)
    loaded_rows = load_all(RAW_DIR, DB_PATH)
    apply_analytics_views(DB_PATH, SQL_PATH)

    conn = sqlite3.connect(DB_PATH)
    try:
        city_count = conn.execute("SELECT COUNT(*) FROM dim_city").fetchone()[0]
        daily_count = conn.execute("SELECT COUNT(*) FROM fact_daily_weather").fetchone()[0]
        summary = conn.execute("SELECT city_name, observed_days, avg_temperature_c, total_precipitation_mm FROM mart_city_weather_summary ORDER BY city_name").fetchall()
    finally:
        conn.close()

    print(f"Extracted files: {len(raw_files)}")
    print(f"Loaded/updated rows: {loaded_rows}")
    print(f"Cities: {city_count}")
    print(f"Daily weather rows: {daily_count}")
    print("Summary:")
    for row in summary:
        print(f"- {row[0]}: {row[1]} days, avg temp {row[2]}°C, precipitation {row[3]} mm")


if __name__ == "__main__":
    main()
