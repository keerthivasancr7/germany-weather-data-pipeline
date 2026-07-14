import sqlite3
import unittest
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "weather_warehouse.db"


class TestDataQuality(unittest.TestCase):
    def test_database_exists_after_pipeline_run(self):
        self.assertTrue(DB_PATH.exists(), "Run: python3 -m src.run_pipeline first")

    def test_no_duplicate_city_date_rows(self):
        conn = sqlite3.connect(DB_PATH)
        try:
            duplicates = conn.execute(
                """
                SELECT COUNT(*) FROM (
                    SELECT city_id, weather_date, COUNT(*) AS row_count
                    FROM fact_daily_weather
                    GROUP BY city_id, weather_date
                    HAVING row_count > 1
                )
                """
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(duplicates, 0)

    def test_required_analytics_view_has_rows(self):
        conn = sqlite3.connect(DB_PATH)
        try:
            rows = conn.execute("SELECT COUNT(*) FROM mart_city_weather_daily").fetchone()[0]
        finally:
            conn.close()
        self.assertGreater(rows, 0)


if __name__ == "__main__":
    unittest.main()
