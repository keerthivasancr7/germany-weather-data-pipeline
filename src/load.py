from __future__ import annotations

import json
import sqlite3
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS dim_city (
    city_id TEXT PRIMARY KEY,
    city_name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_daily_weather (
    city_id TEXT NOT NULL,
    weather_date TEXT NOT NULL,
    temperature_2m_max REAL,
    temperature_2m_min REAL,
    temperature_2m_mean REAL,
    precipitation_sum REAL,
    rain_sum REAL,
    wind_speed_10m_max REAL,
    loaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (city_id, weather_date),
    FOREIGN KEY (city_id) REFERENCES dim_city(city_id)
);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL)
    return conn


def load_raw_file(conn: sqlite3.Connection, path: Path) -> int:
    payload = json.loads(path.read_text(encoding="utf-8"))
    city_id = payload["city_id"]
    daily = payload["daily"]
    times = daily["time"]

    conn.execute(
        """
        INSERT INTO dim_city (city_id, city_name, latitude, longitude)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(city_id) DO UPDATE SET
            city_name = excluded.city_name,
            latitude = excluded.latitude,
            longitude = excluded.longitude;
        """,
        (city_id, payload["city_name"], payload["latitude"], payload["longitude"]),
    )

    rows = []
    for idx, weather_date in enumerate(times):
        rows.append(
            (
                city_id,
                weather_date,
                daily.get("temperature_2m_max", [None] * len(times))[idx],
                daily.get("temperature_2m_min", [None] * len(times))[idx],
                daily.get("temperature_2m_mean", [None] * len(times))[idx],
                daily.get("precipitation_sum", [None] * len(times))[idx],
                daily.get("rain_sum", [None] * len(times))[idx],
                daily.get("wind_speed_10m_max", [None] * len(times))[idx],
            )
        )

    conn.executemany(
        """
        INSERT INTO fact_daily_weather (
            city_id, weather_date, temperature_2m_max, temperature_2m_min,
            temperature_2m_mean, precipitation_sum, rain_sum, wind_speed_10m_max
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(city_id, weather_date) DO UPDATE SET
            temperature_2m_max = excluded.temperature_2m_max,
            temperature_2m_min = excluded.temperature_2m_min,
            temperature_2m_mean = excluded.temperature_2m_mean,
            precipitation_sum = excluded.precipitation_sum,
            rain_sum = excluded.rain_sum,
            wind_speed_10m_max = excluded.wind_speed_10m_max,
            loaded_at = CURRENT_TIMESTAMP;
        """,
        rows,
    )
    return len(rows)


def load_all(raw_dir: Path, db_path: Path) -> int:
    conn = connect(db_path)
    total = 0
    try:
        for path in sorted(raw_dir.glob("*.json")):
            total += load_raw_file(conn, path)
        conn.commit()
    finally:
        conn.close()
    return total
