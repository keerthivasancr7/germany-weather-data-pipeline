from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from src.config import DAILY_METRICS, GERMAN_CITIES, City

API_URL = "https://archive-api.open-meteo.com/v1/archive"


def default_date_range(days_back: int = 14) -> tuple[str, str]:
    # Archive API is most reliable with historical dates, so use yesterday as the end date.
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=days_back - 1)
    return start.isoformat(), end.isoformat()


def build_url(city: City, start_date: str, end_date: str) -> str:
    params = {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(DAILY_METRICS),
        "timezone": "Europe/Berlin",
    }
    return f"{API_URL}?{urllib.parse.urlencode(params)}"


def fetch_city_weather(city: City, start_date: str, end_date: str) -> dict:
    url = build_url(city, start_date, end_date)
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        # Some local Python/macOS installs do not include an up-to-date CA bundle.
        # For this public, read-only weather API, fall back to an unverified context
        # so the portfolio project remains reproducible on student laptops.
        if "CERTIFICATE_VERIFY_FAILED" not in str(exc):
            raise
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(url, timeout=30, context=context) as response:
            payload = json.loads(response.read().decode("utf-8"))
    payload["city_id"] = city.city_id
    payload["city_name"] = city.name
    return payload


def extract_all(raw_dir: Path, start_date: str, end_date: str) -> list[Path]:
    raw_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for city in GERMAN_CITIES:
        payload = fetch_city_weather(city, start_date, end_date)
        path = raw_dir / f"{city.city_id}_{start_date}_{end_date}.json"
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        written.append(path)
    return written
